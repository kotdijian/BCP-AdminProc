"""Independent exclusion, coverage, and score checks on the frozen scope experiment."""
from evaluate_scope import D, read, sample, v2, candidate, predict, fingerprint, active
from collections import Counter
from pathlib import Path
import hashlib


def verify():
    items, chosen, frame, ids, rows = sample()
    assert len(items)==len(rows)==1788 and v2.HOLD==candidate.HOLD
    previous = [r['uid'] for p in ('validation/reading','validation_v3/gold','validation_v31/gold')
                for r in read('Analysis/'+p+'.csv')]
    assert len(set(previous))==len(previous)==260
    excluded = set(previous) | set('01367 01205 01211 01213 01229 01233 01482 13111 13214 13219 28221 37206 20219 04302 01100 01000 02000'.split())
    blocked = {fingerprint(items[u]) for u in excluded}
    assert not blocked.intersection(fingerprint(items[u]) for u in ids)
    hashes = {}
    for uid, ps in items.items():
        if uid in v2.HOLD:
            assert not candidate.classify(uid,ps)['group']
            continue
        if not active(ps) or uid in excluded or fingerprint(ps) in blocked:
            continue
        hashes.setdefault(fingerprint(ps),[]).append(uid)
    assert len(hashes)==sum(frame.values())==1080
    # Reconstruct representatives in a separate pass and verify census of changed cases.
    def priority(u):
        return hashlib.sha256(('BCP-20261231-scope-v1/dedup/'+u).encode()).hexdigest()
    selected = [min(group,key=priority) for group in hashes.values()]
    assert set(ids)<=set(selected)
    changes = {u for u in selected if predict(v2,u,items[u])!=predict(candidate,u,items[u])}
    assert changes=={u for u in ids if chosen[u]=='changed'} and len(changes)==27
    assert len(set(ids))==len(ids)==100
    data=read(D/'predictions.csv')
    assert [r['uid'] for r in data]==ids
    for r in data:
        for name,model in [('v2',v2),('scope',candidate)]:
            assert predict(model,r['uid'],items[r['uid']])==tuple(r[name+'_'+k] for k in ('class','sub','strength'))
    for line in read(D/'scores.csv'):
        axis = line['axis']
        group = [r for r in data if line['scope']=='all' or
                 (line['scope']=='changed' and r['uid'] in changes) or
                 (line['scope']=='clear' and r['uncertain']=='0')]
        if axis=='sub_AB':
            group=[r for r in group if r['gold_class'] in ('A','B')]
        if axis=='numeric_gold':
            group=[r for r in group if r['gold_strength']!='NA']
        keys={'class':['class'],'sub_AB':['class','sub'],'strength':['strength'],
              'numeric_gold':['strength'],'class_strength':['class','strength'],
              'all_fields':['class','sub','strength']}[axis]
        assert len(group)==int(line['n'])
        for version in ('v2','scope'):
            matched=[r for r in group if all(r[version+'_'+f]==r['gold_'+f] for f in keys)]
            assert len(matched)==int(line[version+'_correct'])
            counts=Counter(chosen[u] for u in ids)
            def total(records):
                return sum(frame[k]*sum(r['stratum']==k for r in records)/counts[k] for k in frame)
            assert abs(100*total(matched)/total(group)-float(line['weighted_'+version+'_pct']))<0.00051
    print('Verified exclusions, 1080 unique texts, 27 changed, 100 labels and 18 score rows.')


if __name__=='__main__':
    verify()
