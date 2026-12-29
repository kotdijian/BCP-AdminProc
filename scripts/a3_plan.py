"""Freeze up to ten pending A3 tasks and check the earlier acquisition log."""
import csv,json,sys,re
from pathlib import Path
from urllib.parse import urlsplit
def read(p):
    with open(p,encoding="utf8",newline="") as f:return list(csv.DictReader(f))
batch,base=sys.argv[1:]
assert re.fullmatch(r'A3-\d{8}-\d{2}',batch) and re.fullmatch('[0-9a-f]{40}',base)
allrows=read('TASKS.csv')
assert len({r['uid'] for r in allrows})==len(allrows)==517
rows=sorted((r for r in allrows if r['group']=='A3' and r['status']=='pending' and r['assignee']=='agent'),key=lambda r:r['uid'])[:10]
old=read('SourceMetadata/recheck_452/fetches.csv')
prev=read('SourceMetadata/recheck_452/queries.csv')
hosts={'01393':'kuromatsunai.com','06213':'city.nanyo.yamagata.jp','11385':'town.kamisato.saitama.jp','20409':'hirayamura.jp','20412':'urugi.jp','36405':'town.kamiita.lg.jp'}
p=dict(batch_id=batch,base=base,group='A3',scope='4式各上位5件。前回取得URLを照合し未取得の公式案内・添付・様式を優先。登録先のリンクも調査し、検索候補を最大3件開き、必要時にリンクや該当頁を追跡。検索断片のみでは採録しない。',queries={},references={r['uid']:r['reference'] for r in rows},previous={},domains={})
for r in rows:
    u,m=r['uid'],r['municipality']
    host=hosts.get(u,urlsplit(r['reference']).hostname.removeprefix('www.'))
    p['domains'][u]=host
    p['queries'][u]=[f'site:{host} "埋蔵文化財" (様式 OR 申請 OR 発掘届 OR 届出 OR 通知書)',
                     f'site:{host} (遺跡 OR 文化財) (事前協議 OR 開発指導 OR 土地利用 OR 建築確認) 埋蔵',
                     f'{r["prefecture"]} "{m}" "埋蔵文化財" (所在の有無 OR 取扱い OR 確認依頼 OR 事前審査 OR 施工前) -site:sitereports.nabunken.go.jp',f'site:{host} ("埋蔵文化財" OR "包蔵地")']
    assert not set(p['queries'][u]) & {x['query'] for x in prev if x['uid']==u}
    p['previous'][u]=sorted({x[k].split('#')[0] for x in old if x['uid']==u and x['sha256'] for k in ['url','end_url'] if x[k]})
assert rows
dest=Path('SourceMetadata/recheck_517')/batch
dest.mkdir(exist_ok=False)
s=json.dumps(p,ensure_ascii=False,indent=2)+'\n'
(dest/'plan.json').write_text(s)
print(s)
