"""Run from root with M1 or M2, input SHA and optional 'fetch'."""
import json,sys,csv,concurrent.futures
from pathlib import Path
from urllib.parse import urlsplit
from a3_links import download
g,base=sys.argv[1:3]
b=g+'-20261230-01'
D=Path('SourceMetadata/recheck_517')/b
D.mkdir(exist_ok=True)
terms={'20305':'美しいむらづくり条例 開発 文化財','20481':'開発 条例 文化財 事前調査','27366':'宅地開発 指導要綱 文化財','29342':'開発等指導要綱 踏査願','29343':'宅地開発指導要綱 文化財','29402':'埋蔵文化財 事前協議 企画','43433':'土地開発 掘削 文化財','46492':'第2種地区 表12 事前協議 史跡','01604':'埋蔵文化財 近接 事前協議 教育委員会','07303':'重点区域 埋蔵文化財 事前協議','07546':'清戸迫 B地区 事前協議','16321':'埋蔵文化財 遺跡 地図 教育委員会','20407':'関係法令等確認状況報告書 提出','22301':'包蔵地 一覧 遺跡地図','29424':'遺跡有無確認踏査願 開発','30202':'工事申請 包蔵地 確認 水道','33606':'埋蔵文化財 届出 確認','33666':'埋蔵文化財 届出 確認'}
rows=list(csv.DictReader(open('TASKS.csv')))
assert len(rows)==len(set(x['uid'] for x in rows))==517
p=dict(batch_id=b,group=g,base=base,names={},queries={},references={},focus={},scope='指定資料の前後・適用条件と公式掲載元を照合。公式ドメイン2式、各5件まで。追加本文は自治体あたり検索候補最大5件と掲載資料の直接リンクを確認。個別実績・分掌・該当後の届出だけは除外。限定条件、主体、方法、時点を区別し現行性が不明な場合は注記。')
for r in rows:
    if r['group']!=g:continue
    assert r['status']=='pending' and r['assignee']=='agent'
    u=r['uid']; name=p['names'][u]=r['municipality'];url=p['references'][u]=r['reference']
    d=urlsplit(url).hostname.removeprefix('www.')
    p['queries'][u]=[f'site:{d} {name} {terms[u]}',f'site:{d} "埋蔵文化財" (照会 OR 確認 OR 開発 OR 相談 OR 遺跡地図)']
    p['focus'][u]=[r['location'],r['next_action'],r['prior_key']]
assert len(p['queries'])=={'M1':8,'M2':10}[g]
f=D/'plan.json'
if f.exists():
    old=json.loads(f.read_text())
    old.pop("additional",None)
    assert old==p
else:f.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
def fetch(u):
    dest=Path('.manual')/b/u
    dest.mkdir(exist_ok=True,parents=True)
    if (dest/'log').exists():return
    m,s=download(p['references'][u],dest/'source')
    (dest/'text').write_text(s)
    (dest/'log').write_text(json.dumps(m))
if sys.argv[3:]==['fetch']:
    with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(fetch,p['queries']))
