"""Run at repository root with Python 3.10 or later."""
import csv,json,statistics as stats
from collections import Counter
from pathlib import Path
from classify_text import inputs,HOLD
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def dataset():
    root=Path('TextExamples')
    items,hashes=inputs(root)
    meta={}
    for f in sorted(root.glob('[0-9][0-9]_*.json')):
        obj=json.loads(f.read_text(encoding='utf-8-sig'))
        meta[f.name[:2]+'000']=(obj['prefecture_name'],'都道府県')
        for x in obj['municipalities']:
            meta[x['municipality_code']]=(x['municipality_name'],x['municipality_type'])
    tasks=read('TASKS.csv')
    assert len(tasks)==len({r['uid'] for r in tasks}) and set(meta)==set(items)
    hold={r['uid']:r['group'] for r in tasks if r['status']!='done'}
    assert hold==HOLD, '台帳と保留UIDが不一致'
    n={u:sum(t['kind']=='excerpt' and bool(t['text'].strip()) for t in ps) for u,ps in items.items()}
    assert {u for u in items if not n[u]}=={r['uid'] for r in tasks if r['outcome']!='collected'}
    return items,hashes,meta,hold,n
def scopes(meta):
    yield '全国',sorted(meta)
    for key in ['都道府県','市区町村計','政令指定市','特別区','市町村']:
        yield key,[u for u,(_,kind) in sorted(meta.items()) if (kind!='都道府県' if key=='市区町村計' else kind==key)]
def main():
    items,_,meta,hold,n=dataset()
    def summary(k,ids):
        nums=[n[u] for u in ids if n[u]]
        m=len(nums);h=sum(u in hold for u in ids)
        return dict(scope=k,total=len(ids),collected=m,coverage_pct=round(100*m/len(ids),2),
          uncollected=len(ids)-m,no_excerpt=len(ids)-m-h,held=h,eligible=len(ids)-h,excerpts=sum(nums),
          single=nums.count(1),multiple=m-nums.count(1),mean=round(stats.mean(nums),4) if m else '',
          median=stats.median(nums) if m else '',minimum=min(nums,default=''),maximum=max(nums,default=''),
          population_sd=round(stats.pstdev(nums),4) if m else '')
    result=[summary(k,ids) for k,ids in scopes(meta)]
    write('Analysis/source_status.csv',result)
    write('Analysis/source_status_by_prefecture.csv',[dict(pref_code=u[:2],**summary(name,[x for x in meta if x[:2]==u[:2] and x!=u])) for u,(name,kind) in sorted(meta.items()) if kind=='都道府県'])
    rows=[]
    for key,counts in [
       ('収集台帳',Counter((r['status'],r['outcome'] or r['group']) for r in read('TASKS.csv'))),
       ('旧抜粋照合',Counter((r['action'],r['status']) for r in read('Audit/20261230/revisit/review79/check53/status.csv'))),
       ('抜粋の時点',Counter(('excerpt',p.get('temporal_status','無指定')) for v in items.values() for p in v if p['kind']=='excerpt' and p['text'].strip()))]:
        for (a,b),v in sorted(counts.items()):
            rows.append(dict(population=key,status=a,detail=b,n=v,denominator=sum(counts.values()),pct=round(100*v/sum(counts.values()),2)))
    write('Analysis/status_breakdown.csv',rows)
if __name__=='__main__':main()
