"""Run from repository root. Does not touch source files."""
from retry import *
rs=check('retry01')+check('retry02')
extra={r['uid']:r for r in rs}
rows=[r for n in range(1,24) for r in verify(n)]
assert [r['uid'] for r in rows]==[r['uid'] for r in cohort]
def save(f,items):
    with (HERE/f).open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=items[0],lineterminator='\n')
        w.writeheader();w.writerows(items)
sources=[]
for s,r in zip(rows,allrows):
    u=s['uid'];a=extra.get(u,{})
    assert r['uid']==u
    docs=r['documents']+a.get('documents',[])
    idx={h for d in docs for h in d['hits']}
    assert idx<=set(range(1,int(s['excerpts'])+1))
    state=('全抜粋一致' if len(idx)==int(s['excerpts']) else '一部一致' if idx else '一致未確認' if any(d['lines'] for d in docs) else '本文未取得')
    s.update(all_routes=state,all_matched=len(idx),total_queries=len(r['queries'])+len(a.get('queries',[])),total_requests=len(docs),total_returned=sum(bool(d['lines']) for d in docs),retry_review=a.get('review',''))
    for b,obj in [(s['batch'],r),('retry01' if a in rs[:10] else 'retry02',a)]:
        for d in obj.get('documents',[]):
            sources.append(dict(uid=u,name=s['name'],batch=b,doc=d['k'],source_id=d.get('source_id') or b+'-'+u+'-'+d['k'],via=d['via'],jst=jst(d['at']),url=d['url'],status=d['status'],matched=' '.join(map(str,d['hits'])),locator=d['locator']))
save('229.csv',rows)
save('unmatched.csv',[s for s in rows if s['all_routes']!='全抜粋一致'])
save('documents.csv',sources)
for action in ['再取得候補','再探索候補','']:
    sub=[s for s in rows if not action or s['action']==action]
    print(action,len(sub),Counter(s['all_routes'] for s in sub),[sum(int(s[k]) for s in sub) for k in ('excerpts','all_matched','total_queries','total_requests','total_returned')])
print('追加一致',[s['name'] for s in rows if s['all_routes']=='全抜粋一致' and s['match']!='全抜粋一致'])
print('本文未取得','、'.join(s['name'] for s in rows if not s['total_returned']))
