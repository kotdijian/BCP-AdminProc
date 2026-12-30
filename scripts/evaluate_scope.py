"""Frozen v2/scope-1 paired validation, Python 3.11+ standard library."""
import argparse,csv,json,hashlib,math,unicodedata,re
from pathlib import Path
from collections import Counter
import classify_text as v2
import classify_scope as candidate
from status_statistics import read,write

D=Path('Analysis/validation_scope')
SEED='BCP-20261231-scope-v1'
QUOTA={'changed':27,'A':25,'B':14,'C':8,'D_numeric':12,'D_NA':10,'U':4}
def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()
def rank(u,purpose):
    return sha(SEED+'/'+purpose+'/'+u)
def active(ps):
    return [p['text'] for p in ps if p['kind']=='excerpt' and p['text'].strip()
            and p.get('temporal_status','unspecified') in ('current','unspecified')]
def fingerprint(ps):
    return sha(re.sub(r'\s+','',unicodedata.normalize('NFKC',''.join(active(ps)))))
def sample():
    items,hashes=v2.inputs(Path('TextExamples'))
    assert hashes==json.loads(Path('Analysis/manifest.json').read_text())['inputs']
    used={x['uid'] for x in read('Analysis/validation/reading.csv')}
    assert len(used)==60
    # Also remove named development cases outside the prior 60.
    excluded=used|set('01367 01205 01211 01213 01229 01233 01482 13111 13214 13219 28221 37206 20219 04302 01100 01000 02000'.split())
    first={x['uid'] for x in read('Analysis/validation_v3/gold.csv')}
    assert len(first)==100 and not first&used
    previous={x['uid'] for x in read('Analysis/validation_v31/gold.csv')}
    assert len(previous)==100 and not previous & (first|used)
    excluded.update(first|previous)
    seen={fingerprint(items[u]) for u in excluded}
    rows={r['uid']:r for r in read('Analysis/classification.csv')}
    strata={k:[] for k in QUOTA}
    for u in sorted(items,key=lambda u:rank(u,'dedup')):
        if u in excluded or u in v2.HOLD or not active(items[u]):continue
        h=fingerprint(items[u])
        if h in seen:continue
        seen.add(h)
        k=rows[u]['class']
        if k=='D':k+='_'+('NA' if rows[u]['wording_strength']=='NA' else 'numeric')
        if predict(v2,u,items[u])!=predict(candidate,u,items[u]):
            k='changed'
        strata[k].append(u)
    frame={k:len(us) for k,us in strata.items()}
    assert frame["changed"]==QUOTA["changed"],frame
    chosen={u:k for k,us in strata.items() for u in sorted(us,key=lambda u:rank(u,'select'))[:QUOTA[k]]}
    assert Counter(chosen.values())==Counter(QUOTA)
    ids=sorted(chosen,key=lambda u:rank(u,'blind'))
    assert len({fingerprint(items[u]) for u in ids})==len(ids) and not (set(ids)&used)
    return items,chosen,frame,ids,rows

def signature():
    return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (Path('scripts/classify_text.py'),Path('scripts/classify_scope.py'),Path('Analysis/classification.csv'),Path('Analysis/validation/reading.csv'),Path('Analysis/validation_v3/gold.csv'),Path('Analysis/validation_v31/gold.csv'),Path('scripts/evaluate_scope.py'))}

def predict(model,uid,ps):
    ans=model.classify(uid,ps)
    c=ans['group']
    sub='|'.join(sorted({r['code'] for r in ans['details'] if c in ('A','B') and r['code'][0]==c}))
    return c,sub,str(ans['strength'])

def exact(gains,losses):
    n=gains+losses
    return min(1,2*sum(math.comb(n,k) for k in range(min(gains,losses)+1))/2**n)

def evaluate():
    items,chosen,frame,ids,rows=sample()
    frozen=json.loads((D/'freeze.json').read_text())
    assert frozen==dict(files=signature(),seed=SEED,quota=QUOTA,frame=frame,order_sha256=sha(','.join(ids)))
    gold=read(D/'gold.csv')
    assert [r['uid'] for r in gold]==ids and len(set(ids))==100
    result=[]
    for i,r in enumerate(gold):
        u=r['uid']
        assert int(r['blind_id'])==i and r['excerpt_sha256']==fingerprint(items[u])
        assert r['gold_class'] in 'ABCDU' and r['gold_strength'] in ('0','1','2','3','NA')
        if r['gold_class'] in ('A','B'):
            assert all(c[0]==r['gold_class'] and c in (set(v2.CONDITIONS)|{'A2'}) for c in r['gold_sub'].split('|'))
        else:assert not r['gold_sub']
        k=chosen[u]
        z=dict(**r,name=rows[u]['name'],stratum=k,weight=frame[k]/QUOTA[k])
        for version,model in [('v2',v2),('scope',candidate)]:
            c,s,n=predict(model,u,items[u])
            if version=='v2':
                assert (c,s,n)==tuple(rows[u][f] for f in ('class','subclass','wording_strength'))
            z.update({version+'_class':c,version+'_sub':s,version+'_strength':n})
        result.append(z)
    write(D/'predictions.csv',result)
    write(D/'strata.csv',[dict(stratum=k,frame=frame[k],sample=n,weight=frame[k]/n) for k,n in QUOTA.items()])
    scores=[]
    for scope,subset in [('all',result),('changed',[x for x in result if x["stratum"]=="changed"]),('clear',[x for x in result if x['uncertain']=='0'])]:
        def metric(axis,fields,selected):
            den=sum(x['weight'] for x in selected)
            def hit(x,v):
                return all(x[v+'_'+f]==x['gold_'+f] for f in fields)
            old=sum(hit(x,'v2') for x in selected)
            new=sum(hit(x,'scope') for x in selected)
            up=sum(not hit(x,'v2') and hit(x,'scope') for x in selected)
            down=sum(hit(x,'v2') and not hit(x,'scope') for x in selected)
            assert new-old==up-down
            n=len(selected)
            weighted=[sum(x['weight']*hit(x,v) for x in selected)/den for v in ('v2','scope')]
            scores.append(dict(scope=scope,axis=axis,n=n,v2_correct=old,scope_correct=new,
                v2_pct=round(100*old/n,3),scope_pct=round(100*new/n,3),difference_pp=round(100*(new-old)/n,3),
                gained=up,lost=down,mcnemar_exact_p=round(exact(up,down),6),
                weighted_v2_pct=round(100*weighted[0],3),weighted_scope_pct=round(100*weighted[1],3)))
        metric('class',['class'],subset)
        metric('sub_AB',['class','sub'],[x for x in subset if x['gold_class'] in 'AB'])
        metric('strength',['strength'],subset)
        metric('numeric_gold',['strength'],[x for x in subset if x['gold_strength']!='NA'])
        metric('class_strength',['class','strength'],subset)
        metric('all_fields',['class','sub','strength'],subset)
    write(D/'scores.csv',scores)
    counts=[];cat=[]
    for v in ('v2','scope'):
        for axis,keys in [('class','ABCDU'),('strength',['0','1','2','3','NA'])]:
            for g in keys:
                subset=[r for r in result if r['gold_'+axis]==g]
                counter=Counter(r[v+'_'+axis] for r in subset)
                for j in keys:
                    counts.append(dict(version=v,axis=axis,gold=g,pred=j,n=counter[j]))
        for axis,keys in [('class','ABCDU'),('sub',sorted(set(v2.CONDITIONS)|{'A2'}))]:
            for g in keys:
                a={r['uid'] for r in result if g in r['gold_'+axis].split('|')}
                b={r['uid'] for r in result if g in r[v+'_'+axis].split('|')}
                c=len(a&b)
                cat.append(dict(version=v,axis=axis,label=g,gold=len(a),predicted=len(b),correct=c,
                    precision=round(c/len(b),4) if b else '',recall=round(c/len(a),4) if a else '',
                    f1=round(2*c/(len(a)+len(b)),4) if a or b else ''))
    write(D/'confusion.csv',counts)
    write(D/'by_label.csv',cat)
    probes=[]
    for x in read('Analysis/validation/probes_input.csv'):
        r=dict(**x)
        for k,model in [('v2',v2),('scope',candidate)]:
            c,s,n=predict(model,'00000',[dict(kind='excerpt',text=x['text'])])
            r[k]=int((s or c,n)==(x['expected'],x['expected_strength']))
        probes.append(r)
    write(D/'development_checks.csv',probes)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--blind',type=Path,help='Write unlabeled excerpts to a private working file')
    args=cli.parse_args()
    if args.blind:
        items,_,_,ids,_=sample()
        args.blind.write_text(json.dumps([' / '.join(active(items[u])) for u in ids],ensure_ascii=False),encoding='utf-8')
    else:evaluate()
