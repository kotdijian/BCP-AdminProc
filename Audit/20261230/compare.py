"""Join the published search and review logs. No search is replayed."""
from audit import *
def combine(s):
    return [r for i in range(1,4) for r in read(OUT/f'{i}_{s}.csv')]
queries,hits,opens,cases=map(combine,['queries','hits','opens','cases'])
assert [r['uid'] for r in cases]==[x[0] for x in sample]
assert len(queries)==len(set(r['query_id'] for r in queries))==83
assert len(hits)==475 and len(opens)==95
for r in queries:
    h=[x for x in hits if x['query_id']==r['query_id'] and x['uid']==r['uid']]
    assert [int(x['rank']) for x in h]==list(range(1,int(r['returned'])+1))
assert sum(int(r['returned']) for r in queries)==len(hits)
lookup={r['uid']:r for r in read(OUT/'municipalities.csv')}
review=[];events=[]
for c in cases:
    u=c['uid'];a=lookup[u]
    refs={x['ref']:x for x in opens if x['uid']==u}
    docs=[refs[k] for k in c['evidence'].split()]
    assert all(any(q['uid']==u and q['query_id'].startswith(k) for q in queries) for k in 'ABC')
    review.append(dict(**c,audit_action=a['action'],baseline_candidates=a['urls'],opened=sum(d['result']=='本文返却' for d in docs),unavailable=sum(d['result']=='未取得' for d in docs)))
    for d in docs:
        events.append(dict(uid=u,name=c['name'],ref=d['ref'],result=d['result'],url=d['url'],title=d['title'],retrieved_jst=d['jst']))
write('comparison.csv',review);write('evidence.csv',events)
for k in ('result','first_type','audit_action'):
    print(k,Counter(x[k] for x in review))
print(Counter(r['result'] for r in opens))
