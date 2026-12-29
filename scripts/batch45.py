"""Apply reviewed A4/A5 JSONL from stdin, verify replay and update the dashboard."""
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
assert sum(pending[k] for k in ['M1','M2','M3','M4'])==53
n=pending['A5']
nextstep="A5の3件。404の登録先の移転・掲載元を探索。" if n else "自動調査A1〜A5終了。次はM1・M2の18件を個別精査。"
logs=[json.loads((B/(u+'.json')).read_text()) for u in sorted(p['queries'])]
summary='\n'.join(f"|[{r['uid']} {p['names'][r['uid']]}]({B}/{r['uid']}.json)|{len(p['retry'][r['uid']])}|{r['decision']['note']}|" for r in logs)
status.write_text(f"""# 全国調査の再開地点

2026-12-30 JST ｜ 資料収集・整備 ｜ {b} 完了

最新入力版 [{p['base'][:7]}](https://github.com/kotdijian/BCP-AdminProc/commit/{p['base']})。全国1,788自治体中、原文あり{1271+c:,}（都道府県47、市区町村{1224+c:,}）、なし{517-c}。該否照会の判定は保留。

[TASKS.csv](TASKS.csv) は開始時517件を固定。done {len(done)}（collected {c}、no_excerpt {len(done)-c}）、pending {sum(pending.values())}。自動未着手{n}（A1〜A4 0、A5 {n}）、個別精査18（M1 8、M2 10）、ユーザー35（M3 10、M4 25）。

## 次の一手

{nextstep} [手順](scripts/README.md) を参照。M3・M4は元表P・Q列をUIDで照合。未入力は保留。既収録分の取得方法再点検・再分類・比較分析は保留。

{history}

## {g}の記録

[{b}]({B}/plan.json) で{len(logs)}自治体を再調査。原文追加{sum('rank' in r['decision'] for r in logs)}自治体。URL数は各自治体内で重複排除。未採録は案内の不存在を意味しない。

|自治体・ログ|再試行URL数|確認範囲と採否|
|---|---:|---|
{summary}
""")
print(json.dumps(changed+['STATUS.md']+list(map(str,B.glob('*.json')))))
