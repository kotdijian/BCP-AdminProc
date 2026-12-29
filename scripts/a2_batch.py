"""Apply reviewed A2 JSONL from stdin, verify replay and update the dashboard."""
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
assert len(missing)<=len(rows)-4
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
pending=[r for r in a if r["status"]=="pending" and r["group"]=="A2"]
n=len(pending)
c=sum(r["outcome"]=="collected" for r in done)
status=Path("STATUS.md")
s=status.read_text()
a1=s[s.index("## A1の記録"):].split("## 次の一手")[0].split("## A2の記録")[0].strip()
stats=[]
for folder in sorted(B.parent.glob('A2-*')):
    if folder.name>b:continue
    logs=[json.loads(f.read_text()) for f in folder.glob('[0-9]*.json')]
    stats.append(f"|[{folder.name}]({folder}/plan.json)|{len(logs)}|{sum(x['prior']['status']=='ok' for x in logs)}|{sum(x['count'] for x in logs)}|{sum(not x['count'] for x in logs)}|{sum(v['status']=='ok' for x in logs for v in x['views'])}|{sum('rank' in x['decision'] for x in logs)}|")
nextstep=f"A2の未着手先頭{min(10,n)}件（{pending[0]['uid']} {pending[0]['municipality']}〜{pending[:10][-1]['uid']} {pending[:10][-1]['municipality']}）" if n else "A3の未着手先頭10件。未取得の案内、添付資料、様式を別語で探索。"
status.write_text(f"""# 全国調査の再開地点

2026-12-30 JST ｜ 資料収集・整備 ｜ {b} 完了

最新入力版 [{p['base'][:7]}](https://github.com/kotdijian/BCP-AdminProc/commit/{p['base']})。再開時は最新mainを確認。全国1,788自治体中、原文あり{1271+c:,}（都道府県47、市区町村{1224+c:,}）、なし{517-c}。該否照会の要請の判定は保留。

[TASKS.csv](TASKS.csv) は開始時の517件を固定。done {len(done)}（collected {c}、no_excerpt {len(done)-c}）、pending {517-len(done)}。自動未着手{166+n}（A1 0、A2 {n}、A3 153、A4 10、A5 3）、個別精査18（M1 8、M2 10）、ユーザー35（M3 10、M4 25）。

## 次の一手

{nextstep} [手順](scripts/README.md) 参照。M1・M2は別バッチ。M3・M4は元表P・Q列をUIDで照合。未入力は保留。既収録分の取得方法再点検・再分類・比較分析は保留。

{a1}

## A2の記録

前回の本文キャッシュは非公開で再利用できず、台帳のURLから再取得。旧版との同一性は未確認。再取得失敗と本文内の未検出はUID別ログで区別。未採録でも記載不存在を意味しない。原文は1自治体1抜粋を選択し、限定条件を注記。取得・検索結果は延べ数。

|計画|対象|元資料テキスト取得|検索結果|検索0件の自治体|代替本文取得|採録自治体|
|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(stats)+'\n')
print(json.dumps(changed+['STATUS.md']+list(map(str,B.glob('*.json')))))
