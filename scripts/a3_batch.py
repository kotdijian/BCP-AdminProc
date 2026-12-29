"""Apply reviewed A3 JSONL from stdin, verify replay and update the dashboard."""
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
pending=[r for r in a if r["status"]=="pending" and r["group"]=="A3"]
n=len(pending)
c=sum(r["outcome"]=="collected" for r in done)
status=Path("STATUS.md")
s=status.read_text()
history=s[s.index("## A1の記録"):].split("## A3の記録")[0].strip()
stats=[]
for folder in sorted(B.parent.glob("A3-*")):
    if folder.name>b:continue
    logs=[json.loads(f.read_text()) for f in folder.glob("[0-9]*.json")]
    stats.append(f"|[{folder.name}]({folder}/plan.json)|{len(logs)}|{sum(x['count'] for x in logs)}|{sum(v['status']=='ok' for x in logs for v in x['views'])}|{sum(h.get('fetch',{}).get('status')=='ok' for x in logs for h in x['links']['candidates'])}|{sum('rank' in x['decision'] for x in logs)}|")
nextstep=f"A3の未着手先頭{min(10,n)}件（{pending[0]['uid']} {pending[0]['municipality']}〜{pending[:10][-1]['uid']} {pending[:10][-1]['municipality']}）" if n else "A4の10件。前回の失敗URLを再試行し、公式トップからの経路を調べる。"
status.write_text(f"""# 全国調査の再開地点

2026-12-30 JST ｜ 資料収集・整備 ｜ {b} 完了

最新入力版 [{p['base'][:7]}](https://github.com/kotdijian/BCP-AdminProc/commit/{p['base']})。再開時は最新mainを確認。全国1,788自治体中、原文あり{1271+c:,}（都道府県47、市区町村{1224+c:,}）、なし{517-c}。該否照会の判定は保留。

[TASKS.csv](TASKS.csv) は開始時517件を固定。done {len(done)}（collected {c}、no_excerpt {len(done)-c}）、pending {517-len(done)}。自動未着手{13+n}（A1 0、A2 0、A3 {n}、A4 10、A5 3）、個別精査18（M1 8、M2 10）、ユーザー35（M3 10、M4 25）。

## 次の一手

{nextstep} [手順](scripts/README.md) を参照。M1・M2は別バッチ。M3・M4は元表P・Q列をUIDで照合。未入力は保留。既収録分の取得方法再点検・再分類・比較分析は保留。

{history}

## A3の記録

各4式、各上位5件。過去の取得履歴を照合し、検索から最大3資料、登録ページから関連する未取得リンク最大2件を確認。取得は延べ数。検索断片のみの資料、該否確認に関係しない実績などは採録しない。未採録は案内の不存在を意味しない。

|計画|対象|検索結果|検索候補本文取得|登録先リンク本文取得|採録自治体|
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(stats)+'\n')
print(json.dumps(changed+['STATUS.md']+list(map(str,B.glob('*.json')))))
