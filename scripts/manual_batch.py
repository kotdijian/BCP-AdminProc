"""Apply reviewed M1/M2 JSONL from stdin, verify replay and update the dashboard."""
from pathlib import Path
import sys,json,subprocess as sp,csv,shutil,tempfile
b=sys.argv[1]
D=Path("SourceMetadata")
B=D/"recheck_517"/b
p=json.loads((B/"plan.json").read_text())
files=[Path("TASKS.csv"),*[D/(s+".csv") for s in ("observations","sources","source_roles")],*[next(Path("TextExamples").glob(k+"_*.json")) for k in sorted({u[:2] for u in p["queries"]})]]
rows=sys.stdin.buffer.readlines()
def run(action,data=None,cwd="."):
    return sp.check_output([sys.executable,str(Path("scripts/recheck517.py").resolve()),action,b],input=data,cwd=cwd)
assert len(rows)==len(p["queries"])
run("record",b"".join(rows[:4]))
missing=run("queue").splitlines()
assert len(missing)<=max(0,len(rows)-4)
run("record",b"".join(rows))
assert not run("queue")
with tempfile.TemporaryDirectory() as tmp:
    before=Path(tmp)/"before"
    after=Path(tmp)/"after"
    for f in files:
        for root in [before,after]:
            (root/f).parent.mkdir(exist_ok=True,parents=True)
            shutil.copy(f,root/f)
    shutil.copytree(B,after/B)
    run("apply",cwd=after)
    sp.check_call([sys.executable,str(Path("scripts/verify517.py").resolve()),str(before),b],cwd=after)
    run("apply")
    assert all(f.read_bytes()==(after/f).read_bytes() for f in files)
    changed=[str(f) for f in files if f.read_bytes()!=(before/f).read_bytes()]
a=list(csv.DictReader(open("TASKS.csv")))
done=[r for r in a if r["status"]=="done"]
from collections import Counter
g=p['group']
pending=Counter(x['group'] for x in a if x['status']=='pending')
c=sum(x['outcome']=='collected' for x in done)
status=Path('STATUS.md')
s=status.read_text()
history=s[s.index('## A1の記録'):].strip()
assert b+' 完了' not in s and len(a)==517==len(done)+sum(pending.values())
assert pending['M3']==10 and pending['M4']==25 and pending['M1']==0
n=pending['M2']
assert n==(10 if g=="M1" else 0)
nextstep="M2の10件を個別精査。" if n else "自動調査とM1・M2の個別精査は終了。M3・M4はユーザー確認を待つ。"
logs=[json.loads((B/(u+'.json')).read_text()) for u in sorted(p['queries'])]
summary='\n'.join(f"|[{r['uid']} {p['names'][r['uid']]}]({B}/{r['uid']}.json)|{'採録' if r['decision'].get('rank') else '未採録'}|{r['decision']['note']}|" for r in logs)
status.write_text(f"""# 全国調査の再開地点

2026-12-30 JST ｜ 資料収集・整備 ｜ {b} 完了

最新入力版 [{p['base'][:7]}](https://github.com/kotdijian/BCP-AdminProc/commit/{p['base']})。全国1,788自治体中、原文あり{1271+c:,}（都道府県47、市区町村{1224+c:,}）、なし{517-c}。該否照会の判定は保留。

[TASKS.csv](TASKS.csv) は開始時517件を固定。done {len(done)}（collected {c}、no_excerpt {len(done)-c}）、pending {sum(pending.values())}。自動未着手0（A1〜A5）、個別精査残り{n}（M1 0、M2 {n}）、ユーザー35（M3 10、M4 25）。

## 次の一手

{nextstep} [手順](scripts/README.md) を参照。M3・M4は元表P・Q列をUIDで照合。未入力は保留。既収録分の取得方法再点検・再分類・比較分析は保留。

{history}

## {g}の記録

[{b}]({B}/plan.json) で{len(logs)}自治体を再調査。原文追加{sum('rank' in r['decision'] for r in logs)}自治体。事前調査、該否照会、限定区域の協議は区別し、収録を全件照会の根拠とはしない。未採録は案内の不存在を意味しない。

|自治体・ログ|判定|確認範囲と採否|
|---|---|---|
{summary}
""")
print(json.dumps(changed+['STATUS.md']+list(map(str,B.glob('*.json')))))
