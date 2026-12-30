"""python Audit/20261230/revisit/process.py <batch> <parent> <capture.json>
Without arguments verify all stored batches against the immutable 229-row list."""
import csv,sys,json,io,hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta,timezone
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from audit import read,SM,data,excerpts
base='89422381c22ae751fcb28f5b575cdf756ea450dd'
cohort=read(HERE.parent/'followup.csv')
assert len({r['uid'] for r in cohort})==len(cohort)==229
initial={r[0]:r for r in data}
src={(r['uid'],r['url']):r['source_id'] for r in read(SM/'sources.csv')}
def jst(t):return datetime.fromisoformat(t.replace('Z','+00:00')).astimezone(timezone(timedelta(hours=9))).isoformat(timespec='seconds')
def make(n,parent,capture):
    bid='R229-%02d'%n
    plan=cohort[10*n-10:10*n]
    assert [r['uid'] for r in plan]==[r['uid'] for r in capture]
    summary=[];logs=[]
    for row,raw in zip(plan,capture):
        u=row['uid'];old=excerpts(initial[u][3]);docs=raw['docs'];qs=raw['queries']
        assert qs and set(row['urls'].split(' | '))=={d['url'] for d in docs if d['via']=='original'}
        for q in qs:
            q.update(jst=jst(q['at']),returned=len(q['hits']))
            assert q['status'] in ('返却','0件','応答要確認')
        seen=set();others=set();anchors=[]
        for d in docs:
            d['jst']=jst(d['at']);d['source_id']=src.get((u,d['url'])) or bid+'-'+u+'-'+d['k']
            if d['via'].startswith('Q'):
                assert any(h['key']==d['via'] and h['url']==d['url'] for q in qs for h in q['hits'])
                others.update(d['hits'])
            else:seen.update(d['hits'])
            if d['anchor']:anchors.append(d['k'])
        target=[d for d in docs if not d['via'].startswith('Q')]
        status='全抜粋一致' if len(seen)==len(old) else '一部一致' if seen else '一致未確認' if any(d['lines'] for d in target) else '既存先未取得'
        note=raw.get('review','')
        assert note
        record=dict(uid=u,prefecture=row['prefecture'],name=row['name'],action=row['action'],trigger=row['trigger'],original_date=row['json_date'],original_refs=row['source_ids'],paragraph_hashes=[hashlib.sha256(x['text'].encode()).hexdigest() for x in old],match=status,matched=sorted(seen),also_matched=sorted(others),queries=qs,documents=docs,review=note,original_changed=False)
        logs.append(record)
        summary.append(dict(uid=u,prefecture=row['prefecture'],name=row['name'],batch=bid,action=row['action'],match=status,matched=len(seen),excerpts=len(old),queries=len(qs),hits=sum(len(q['hits']) for q in qs),requests=len(docs),returned=sum(bool(d['lines']) for d in docs),other_returned=sum(bool(d['lines']) and d['via'].startswith('Q') for d in docs),anchor_docs=' '.join(anchors),review=note,source_ids=row['source_ids'],original_changed=0))
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=summary[0].keys(),lineterminator='\n');w.writeheader();w.writerows(summary)
    return json.dumps(dict(batch=bid,baseline=base,parent=parent,provider='Web search/open/find',records=logs),ensure_ascii=False,indent=1)+'\n',f.getvalue()
def verify(n):
    prefix=HERE/('%02d'%n)
    js=prefix.with_suffix('.json').read_text()
    log=json.loads(js);cap=[dict(uid=r['uid'],docs=r['documents'],queries=r['queries'],review=r['review']) for r in log['records']]
    assert make(n,log['parent'],cap)==(js,prefix.with_suffix('.csv').read_text())
    return read(prefix.with_suffix('.csv'))
if __name__=='__main__':
    if len(sys.argv)>1:
        n=int(sys.argv[1]);a,b=make(n,sys.argv[2],json.load(open(sys.argv[3])))
        for ext,s in [('json',a),('csv',b)]:(HERE/('%02d.%s'%(n,ext))).write_text(s)
        print(n,Counter(r['match'] for r in verify(n)))
    else:
        rows=[r for i in range(1,24) for r in verify(i)]
        assert [r['uid'] for r in rows]==[r['uid'] for r in cohort]
        print(Counter(r['match'] for r in rows))
