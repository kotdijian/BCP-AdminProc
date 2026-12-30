"""Regenerate matched predictions, agreement, and the blinded sampling frame."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import classify_text as py
from llm_packets import packets,digest
from status_statistics import read,write

D=Path('Analysis/llm_comparison')
SEED='BCP-LLM-20261231-01'


def decode(token):
    assert re.fullmatch(r'(A[12]+[123N]|B[12345]+[123N]|C0|D[0123N]|UN)',token),token
    c, digits, n=token[0],token[1:-1],token[-1]
    assert list(digits)==sorted(set(digits)),token
    return c,'|'.join(c+j for j in digits),'NA' if n=='N' else n


def compare():
    texts,hold,keys=packets()
    inputs,_=py.inputs(Path('TextExamples'))
    refs=read('Analysis/classification.csv')
    raw={b:(D/f'{b}.txt').read_text().split() for b in (1,2,3)}
    assert Counter(b for b,i in keys.values())==Counter({b:len(v) for b,v in raw.items()})
    assert len(refs)==len({r['uid'] for r in refs})==len(texts)
    out=[]
    for ref in refs:
        u=ref['uid']
        p=py.classify(u,inputs[u])
        pc=p['group']
        ps='|'.join(sorted({r['code'] for r in p['details'] if pc in ('A','B') and r['code'][0]==pc}))
        pn=str(p['strength'])
        assert (pc,ps,pn)==tuple(ref[x] for x in ('class','subclass','wording_strength'))
        b=i=lc=ls=ln=diff=''
        status='active'
        if not texts[u]:
            status='held' if u in hold else ('no_excerpt' if ref['status']=='no_excerpt' else 'inactive_only')
        else:
            b,i=keys[texts[u]]
            lc,ls,ln=decode(raw[b][i-1])
            if pc!=lc:diff='class'
            elif ps!=ls:diff='sub' if pn==ln else 'sub_strength'
            elif pn!=ln:diff='strength'
            else:diff='agree'
        out.append(dict(uid=u,name=ref['name'],status=status,batch=b,position=i,
                        py_class=pc,py_sub=ps,py_strength=pn,llm_class=lc,llm_sub=ls,llm_strength=ln,
                        comparison=diff))
    write(D/'comparison.csv',out)
    return [r for r in out if r['status']=='active'],texts


def metrics(rows):
    stats=[]
    matrices=[]
    def metric(name,data,cols,ordinal=False):
        def label(r,m):
            return '/'.join(r[m+'_'+c] for c in cols)
        pairs=Counter((label(r,'py'),label(r,'llm')) for r in data)
        n=len(data)
        a=Counter(x for x,y in pairs.elements())
        b=Counter(y for x,y in pairs.elements())
        hits=sum(v for (x,y),v in pairs.items() if x==y)
        def loss(x,y):
            return abs(int(x)-int(y)) if ordinal else int(x!=y)
        obs=sum(loss(x,y)*v for (x,y),v in pairs.items())/n
        exp=sum(loss(x,y)*a[x]*b[y] for x in a for y in b)/(n*n)
        stats.append(dict(axis=name,n=n,equal=hits,unequal=n-hits,agreement_pct=round(100*hits/n,3),
                          kappa=round(1-obs/exp,6) if exp else '',weight='linear' if ordinal else 'nominal'))
        for (x,y),v in sorted(pairs.items()):
            matrices.append(dict(axis=name,python_label=x,llm_label=y,n=v))
    metric('class',rows,['class'])
    metric('sub_union',[r for r in rows if r['py_sub'] or r['llm_sub']],['sub'])
    metric('sub_both',[r for r in rows if r['py_sub'] and r['llm_sub']],['sub'])
    metric('sub_same_class',[r for r in rows if r['py_sub'] and r['py_class']==r['llm_class']],['sub'])
    metric('strength',rows,['strength'])
    metric('numeric_both',[r for r in rows if 'NA' not in (r['py_strength'],r['llm_strength'])],['strength'],True)
    metric('all',rows,['class','sub','strength'])
    write(D/'agreement.csv',stats)
    write(D/'cross.csv',matrices)


def sample(rows,texts,destination=None):
    quota={'agree_A':7,'agree_B':6,'agree_C':5,'agree_D':9,'agree_U':3,
           'class':37,'sub':15,'strength':15,'sub_strength':3}
    strata=defaultdict(list)
    for r in rows:
        k=r['comparison']
        if k=='agree':
            k+='_'+r['py_class']
        strata[k].append(r['uid'])
    assert set(quota)==set(strata)
    selected={}
    counts=[]
    for k,n in quota.items():
        pool=strata[k]
        assert len(pool)>=n
        for u in sorted(pool,key=lambda u:digest(SEED+'/draw/'+u))[:n]:
            selected[u]=k
        counts.append(dict(stratum=k,N=len(pool),n=n,weight=len(pool)/n))
    assert len(selected)==100 and sum(k.startswith('agree') for k in selected.values())==30
    write(D/'sampling.csv',counts)
    order=sorted(selected,key=lambda u:digest(SEED+'/order/'+u))
    blind=[dict(id=f'R{i:03}',text='\n\n'.join(texts[u])) for i,u in enumerate(order,1)]
    assert len({x['text'] for x in blind})==100
    if destination:
        destination.mkdir(parents=True,exist_ok=True)
        (destination/'blind.json').write_text(json.dumps(blind,ensure_ascii=False),encoding='utf-8')
        write(destination/'key.csv',[dict(id=x['id'],uid=u,stratum=selected[u]) for x,u in zip(blind,order)])
    return blind


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--private',type=Path,help='Local review material and separate key. Do not share key with reviewers.')
    args=cli.parse_args()
    rows,texts=compare()
    metrics(rows)
    sample(rows,texts,args.private)
