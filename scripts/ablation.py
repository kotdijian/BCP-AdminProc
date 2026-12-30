"""Run at the repository root with Python 3.11+. Reuses frozen reference labels."""
from itertools import combinations
from math import comb, isclose
from pathlib import Path
import hashlib
import json

import ablation_rules
import evaluate_v31 as base
import evaluate_v3 as first
from status_statistics import read, write

OUT = Path('Analysis/ablation')
FEATURES = {1:'照会目的', 2:'文脈', 4:'条件', 8:'強度の係り先', 16:'地図'}
AXES = {'class':(0,), 'sub_AB':(0,1), 'strength':(2,), 'numeric_gold':(2,), 'all_fields':(0,1,2)}
FULL = 31
tables = {k:[] for k in ('scores','effects','interactions','changes','patterns')}


def triple(row, prefix):
    return tuple(row[prefix+'_'+k] for k in ('class','sub','strength'))


def check_endpoints(items):
    assert len(items) == 1788 and base.v2.HOLD == base.v3.HOLD
    for uid, ps in items.items():
        for mask, model in [(0,base.v2),(FULL,base.v3)]:
            if uid in base.v2.HOLD:
                assert ablation_rules.predict(uid,ps,mask) == ('','','')
            else:
                assert ablation_rules.predict(uid,ps,mask) == base.predict(model,uid,ps), (uid,mask)


def shapley(values, bit):
    # Sum over all predecessor sets in the 5! equally likely orders.
    return sum((values[m|bit]-values[m])/(5*comb(4,m.bit_count()))
               for m in range(32) if not m & bit)


def analyze(sample, scope, rows, predictions):
    for axis, fields in AXES.items():
        data = [r for r in rows if (axis!='sub_AB' or r['gold_class'] in ('A','B'))
                and (axis!='numeric_gold' or r['gold_strength']!='NA')]
        weights = {r['uid']:float(r['weight']) for r in data}
        denominator = sum(weights.values())
        n = len(data)
        key = dict(sample=sample,scope=scope,axis=axis,n=n)
        hits, rates, weighted = [], [], []
        for m in range(32):
            correct = {r['uid'] for r in data if all(
                predictions[r['uid']][m][i] == triple(r,'gold')[i] for i in fields)}
            hits.append(correct)
            rates.append(100*len(correct)/n)
            weighted.append(100*sum(w for u,w in weights.items() if u in correct)/denominator)
            tables['scores'].append(dict(**key,mask=m,enabled='|'.join(
                name for bit,name in FEATURES.items() if bit&m) or 'v2',
                correct=len(correct),accuracy=round(rates[m],6),weighted=round(weighted[m],6)))
        for values in (rates,weighted):
            assert isclose(sum(shapley(values,b) for b in FEATURES),
                           values[FULL]-values[0],abs_tol=1e-9)
        for bit, name in FEATURES.items():
            effects = dict(**key,feature=name,bit=bit)
            for label, start in [('alone',0),('last',FULL^bit)]:
                end = start|bit
                effects[label+'_gain'] = len(hits[end]-hits[start])
                effects[label+'_loss'] = len(hits[start]-hits[end])
                effects[label+'_pp'] = round(rates[end]-rates[start],6)
            diff = [len(hits[m|bit])-len(hits[m]) for m in range(32) if not m&bit]
            effects.update(positive=sum(x>0 for x in diff),negative=sum(x<0 for x in diff),
                           zero=diff.count(0),shapley_pp=round(shapley(rates,bit),6),
                           weighted_shapley_pp=round(shapley(weighted,bit),6))
            tables['effects'].append(effects)
        for a,b in combinations(FEATURES,2):
            # Mean second difference across the eight configurations of other features.
            d = [rates[m|a|b]-rates[m|a]-rates[m|b]+rates[m] for m in range(32) if not m&(a|b)]
            tables['interactions'].append(dict(**key,first=FEATURES[a],second=FEATURES[b],
                mean_pp=round(sum(d)/8,6),min_pp=round(min(d),6),max_pp=round(max(d),6)))


def evaluate(sample, module, items):
    _, chosen, frame, ids, _ = module.sample()
    gold = read(module.D/'gold.csv')
    assert [r['uid'] for r in gold] == ids and len(set(ids)) == 100
    rows = []
    predictions = {}
    for r in gold:
        u = r['uid']
        assert r['excerpt_sha256'] == base.fingerprint(items[u])
        k = chosen[u]
        rows.append(dict(**r,weight=frame[k]/module.QUOTA[k]))
        p = [ablation_rules.predict(u,items[u],m) for m in range(32)]
        predictions[u] = p
        if len(set(p)) == 1:
            continue
        info = dict(sample=sample,uid=u,uncertain=r['uncertain'],gold='/'.join(triple(r,'gold')))
        for value in sorted(set(p)):
            tables['patterns'].append(dict(**info,prediction='/'.join(value),
                masks='|'.join(str(i) for i,x in enumerate(p) if x==value)))
        for bit, name in FEATURES.items():
            for label, start in [('alone',0),('last',FULL^bit)]:
                end = start|bit
                if p[start]!=p[end]:
                    tables['changes'].append(dict(**info,feature=name,contrast=label,
                        before='/'.join(p[start]),after='/'.join(p[end])))
    for scope, group in [('all',rows),('clear',[r for r in rows if r['uncertain']=='0'])]:
        analyze(sample,scope,group,predictions)
    if sample == 'final':
        for r in read(module.D/'predictions.csv'):
            assert predictions[r['uid']][0] == triple(r,'v2')
            assert predictions[r['uid']][FULL] == triple(r,'v31')
        for r in read(module.D/'scores.csv'):
            if r['axis'] not in AXES:
                continue
            for m, version in [(0,'v2'),(31,'v31')]:
                rec, = [x for x in tables['scores'] if x['sample']==sample and
                        x['axis']==r['axis'] and x['scope']==r['scope'] and x['mask']==m]
                assert rec['correct']==int(r[version+'_correct'])
                assert abs(rec['weighted']-float(r['weighted_'+version+'_pct'])) < .00051
    return set(ids)


def main():
    OUT.mkdir(exist_ok=True)
    for rows in tables.values():
        rows.clear()
    items = base.sample()[0]
    check_endpoints(items)
    final = evaluate('final',base,items)
    dev = evaluate('development',first,items)
    assert not final & dev
    for name,rows in tables.items():
        write(OUT/(name+'.csv'),rows)
    files = [Path(x.__file__) for x in (base,first,base.v2,base.v3,ablation_rules)] + [
        Path(__file__),base.D/'gold.csv',first.D/'gold.csv',Path('Analysis/manifest.json')]
    manifest = dict(baseline='a854ebdf2d34e321e11311eeeb39f214f4259e03',bits=FEATURES,
                    endpoint_checks=len(items)-len(base.v2.HOLD),hold=len(base.v2.HOLD),
                    sha256={str(p.relative_to(Path.cwd()) if p.is_absolute() else p):
                            hashlib.sha256(p.read_bytes()).hexdigest() for p in files+sorted(OUT.glob('*.csv'))})
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
