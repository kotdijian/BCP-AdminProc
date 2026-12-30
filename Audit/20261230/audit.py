"""Run at repository root using Python 3.10+ against the pinned input."""
import csv,json,hashlib,re,sys
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import urlsplit
from datetime import date
BASE='ef552c7b206230e9e3d58cd3ff7d1de57d78f667'
OUT=Path(__file__).resolve().parent
SM=Path('SourceMetadata')
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def items():
    for p in sorted(Path('TextExamples').glob('*.json')):
        j=json.loads(p.read_text(encoding='utf8'))
        pref=j['prefecture_name']
        yield j['prefecture_code']+'000',pref,pref,j['prefecture_materials'],j.get('prefecture_retrieved_date'),{}
        for m in j['municipalities']:
            yield m['municipality_code'],pref,m['municipality_name'],m['paragraphs'],m.get('retrieved_date'),m.get('source_catalog') or {}
def excerpts(ps):
    return [x for x in ps if x['kind']=='excerpt' and x['text'].strip()]
tasks={r['uid']:r for r in read('TASKS.csv')}
allrows=list(items())
data=[r for r in allrows if excerpts(r[3])]
def strata(r):
    u,p,n,*_=r
    return ('東北北海道' if int(u[:2])<=7 else '関東中部' if int(u[:2])<=23 else '近畿中国四国' if int(u[:2])<=39 else '九州沖縄')+'_'+('都道府県' if n==p else '市区' if n.endswith(('市','区')) else '町村')
def key(u):
    return hashlib.sha256(('20261230:'+u).encode()).hexdigest()
pool=defaultdict(list)
for r in data:
    if r[0] not in tasks:pool[strata(r)].append(r)
sample=[r for st in sorted(pool) for r in sorted(pool[st],key=lambda r:key(r[0]))[:2]]
def run():
    obs={r['uid']:r for r in read(SM/'observations.csv')}
    sources=read(SM/'sources.csv')
    byid={r['source_id']:r for r in sources}
    assert len(byid)==len(sources)
    urls=defaultdict(set);pdfs=defaultdict(set)
    for r in sources:
        if r['url']:urls[r['uid'],r['url']].add(r['source_id'])
        if '.pdf' in r['url'].lower():pdfs[r['uid'],r['url'].split('#')[0]].add(r['source_id'])
    roles=defaultdict(list)
    for r in read(SM/'source_roles.csv'):
        if r['source_role']!='retired':roles[r['source_id']].append(r)
    q={r['uid'] for r in read(SM/'search_queries.csv')}
    q2={r['uid'] for r in read(SM/'recheck_452/summary.csv')}
    assert len(data)==1364 and len(allrows)==len(obs)==1788 and set(obs)=={r[0] for r in allrows}
    assert len(tasks)==517 and len(set(r[0] for r in data)-tasks.keys())==1271
    assert {r[0] for r in data}&tasks.keys()=={k for k,v in tasks.items() if v['outcome']=='collected'}
    details=[];summary=[]
    def links(x):return {l['url'] for l in x.get('links',[]) if l.get('url')}
    def fmt(xs):return ' | '.join(sorted(set(filter(None,xs))))
    for u,p,n,ps,dt,cat in data:
        o=obs[u];flags=set();reasons=set();red=set();local=set()
        base=dict(uid=u,prefecture=p,name=n,group='追加93' if u in tasks else '517件再調査開始時')
        def urlok(v):return urlsplit(v).scheme in ['http','https'] and bool(urlsplit(v).netloc)
        refs={o[col] for col in ['primary_source_id','collected_source_id','additional_check_source_id'] if o[col]}
        if any(byid.get(k,{}).get('uid')!=u for k in refs):flags.add('出典ID参照不整合')
        catalog={cat.get(f) for f in ['collected_url','additional_check_url']}-{None,''}
        if any(not urls[u,v] for v in catalog):flags.add('台帳URL未登録')
        if dt and date.fromisoformat(dt)>date(2026,12,30):flags.add('日付範囲外')
        if not dt:flags.add('JSON取得日空欄')
        if not o['checked_on']:flags.add('観測表確認日空欄')
        if u not in q|q2 and u not in tasks:flags.add('指定2表に探索記録なし')
        titles=[x for x in ps if x['kind']=='source_title']
        if not titles:flags.add('JSON資料名段落なし')
        if any(x['kind']=='excerpt' and not x['text'].strip() for x in ps):flags.add('空抜粋併存')
        ex=excerpts(ps)
        text=' '.join(x['text'] for x in ex)
        context=' '.join(x['text'] for x in ps if x['kind'] in ('source_type','source_title','note'))
        if re.search('検索(抄録|抜粋|結果|表示|スニペット)|要照合',context+' '+str(cat.get('source_status') or '')):
            reasons.add('検索抄録等の本文照合')
        if re.search('照会文?未確認|関連資料|照会文ではない',str(cat.get('source_status') or '')+' '+context):
            red.add('関連資料・照会未確認表示')
        if not re.search('事前に調査|あらかじめ調査|指示を受け|と調整|照会|問い合|問合|確認|調べ|調査依頼|相談|協議|該当|有無|お尋ね|おたずね|お問|連絡|参照|ご覧|検索|閲覧|範囲|窓口|必要|回答|チェック',text):
            red.add('確認行為等の語なし')
        if not re.search('埋蔵|包蔵|遺跡|文化財|史跡|周知|開発|工事|建築|建設',text):
            reasons.add('抜粋単独では対象不明')
        if any(len(re.sub(r'\s','',x['text']))<15 for x in ex):reasons.add('15字未満の抜粋')
        if any(re.search('…|\\.\\.\\.|中略',x['text']) for x in ex):flags.add('省略記号あり')
        allids=set();allurls=set()
        for j,x in enumerate(ex,1):
            direct=links(x)
            candidates=direct or (catalog|{v for t in titles for v in links(t)})
            if not candidates:candidates={byid[k]['url'] for k in refs if k in byid and byid[k]['url']}
            if not direct:
                flags.add('抜粋直リンクなし')
                if len(candidates)!=1:reasons.add('複数候補等で対応未確定')
                else:local.add('単一候補の対応確認')
            if not candidates or not all(map(urlok,candidates)):red.add('URLなし・形式不備')
            ids={k for v in candidates for k in urls[u,v]}
            for v in candidates:
                if not urls[u,v]:
                    near=pdfs[u,v.split('#')[0]]
                    if near:
                        flags.add('PDF同一URL・頁指定差')
                        ids.update(near)
                    else:reasons.add('候補URLと出典表不一致')
            if not ids:reasons.add('出典ID未特定')
            allids.update(ids);allurls.update(candidates)
            rs=[r for k in ids for r in roles[k] if r['uid']==u]
            methods={r['acquisition_method'] for r in rs}-{'unknown',''}
            dates={r['acquisition_date'] for r in rs}-{''}
            names={r['source_title'] for r in rs}-{''}
            if not names and not titles:flags.add('資料名候補なし')
            if any(date.fromisoformat(v)>date(2026,12,30) for v in dates):flags.add('日付範囲外')
            if not methods:flags.add('取得方法特定不可')
            if not dates:flags.add('役割表取得日なし')
            if dt and dates and dt not in dates:flags.add('取得日要照合')
            if not any(r['checked_on'] for r in rs):flags.add('役割表確認日なし')
            if not any(r['source_role'] in ('additional_check','primary','municipality_pdf_recheck','prefecture_recheck','collected_in_reclassification') for r in rs):flags.add('主要出典役割なし')
            if any(re.search(r'\.pdf\b',v,re.I) and not re.search(r'#page=\d+',v,re.I) for v in candidates) and not re.search(r'(?:[pP]\.\s*\d+|\d+\s*[頁ペ]|第\s*[0-9０-９]+\s*条)',context+' '+x['text']):
                reasons.add('PDF位置要照合')
            details.append(dict(**base,excerpt_no=j,paragraph_no=next(i for i,z in enumerate(ps,1) if z is x),match='直接' if direct else '候補のみ',source_ids=fmt(ids),urls=fmt(candidates),titles=fmt(names),methods=fmt(methods),dates=fmt(dates),checked=fmt(r['checked_on'] for r in rs),json_date=dt or '',length=len(x['text'].strip())))
        if '空抜粋併存' in flags:reasons.add('空抜粋併存')
        flags.update(reasons|red|local)
        action='再探索候補' if red else '再取得候補' if reasons else '対応確認' if local else '記録点検' if flags else '指摘なし'
        summary.append(dict(**base,action=action,trigger=fmt(red|reasons),issues=fmt(flags),excerpts=len(ex),source_ids=fmt(allids),urls=fmt(allurls),json_date=dt or '',checked_on=o['checked_on'],search_queries=int(u in q),recheck_452=int(u in q2)))
    assert len(details)==1503
    write('municipalities.csv',summary);write('excerpts.csv',details)
    write('followup.csv',sorted([r for r in summary if r['trigger']],key=lambda r:(r['action'],r['uid'])))
    counts=Counter(x for r in summary for x in r['issues'].split(' | ') if x)
    write('counts.csv',[dict(type=k,item=x,count=y) for k,a in [('排他的処理区分',Counter(r['action'] for r in summary)),('重複あり',counts)] for x,y in sorted(a.items())])
    write('sample_frame.csv',[dict(uid=u,prefecture=p,name=n,stratum=st,hash=key(u),rank=i,selected=int(i<=2)) for st in sorted(pool) for i,(u,p,n,*_) in enumerate(sorted(pool[st],key=lambda r:key(r[0])),1)])
    print(Counter(r['action'] for r in summary),counts)
if __name__=='__main__':run()
