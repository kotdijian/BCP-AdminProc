"""Compare archived labels to national-2. Run from repository root."""
from collections import Counter
from pathlib import Path
import argparse, hashlib, json, re
from classify_text import classify,inputs
from status_statistics import read,write

ROOT=Path('Analysis')
OUT=ROOT/'validation'
BASE='73f804b60ad226760fad788ea90f60496de83d93'
CLASSES='ABCDU'
STRENGTH=['0','1','2','3','NA']
def keyed(path):
    data=read(path)
    result={r['uid']:r for r in data}
    assert len(data)==len(result)
    return result
def ratio(a,b):
    return round(a/b,6) if b else ''
def texts(ps):
    return [p['text'] for p in ps if p['kind']=='excerpt' and p['text'].strip() and p.get('temporal_status','unspecified') in ('current','unspecified')]
def subtype(label):
    return '|'.join(sorted(set(re.findall('[AB][1-5]',label))))
def transition(g,h):
    if g==h:return 'same_'+g
    if g in 'ABC' and h=='D':return g+'D'
    if g in 'ABC' and h in 'ABC':return 'switch'
    return 'other'
def key(u):return hashlib.sha256(('check-v1/'+u).encode()).hexdigest()
def compare(previous):
    old=keyed(ROOT/'historical/pre_reclassification/classification.csv')
    new=keyed(ROOT/'classification.csv')
    first,old_hashes=inputs(previous)
    last,new_hashes=inputs(Path('TextExamples'))
    assert old.keys()==new.keys()==first.keys()==last.keys()
    rows=[]
    for u,x in sorted(old.items()):
        y=new[u]
        p,q=texts(first[u]),texts(last[u])
        changes=('same' if q else 'empty') if p==q else ('added' if not p else 'excluded' if not q else 'edited')
        before,after=classify(u,first[u]),classify(u,last[u])
        assert (after['group'],str(after['strength']))==(y['class'],y['wording_strength'])
        g,h=x['class'],y['class']
        state='held' if not h else ('old_blank' if not g else 'paired')
        rows.append(dict(uid=u,name=y['name'],unit=y['unit'],pair=state,inputs=changes,
            old_count=len(p),new_count=len(q),old_method=x['classification_process'],
            old_class=g,replay_class=before['group'],new_class=h,
            old_sub=subtype(x['subclass']),new_sub=subtype(y['subclass']),
            old_strength=x['wording_strength'],replay_strength=str(before['strength']),new_strength=y['wording_strength'],
            new_status=y['status'],transition=transition(g,h) if state=='paired' else ''))
    write(OUT/'pairs.csv',rows)
    probes=[]
    for r in read(OUT/'probes_input.csv'):
        decision=classify('00000',[dict(kind='excerpt',text=r['text'])])
        code='|'.join(sorted({d['code'] for d in decision['details'] if d['code'][0]==decision['group']})) or decision['group']
        value=str(decision['strength'])
        probes.append(dict(**r,actual=code,actual_strength=value,match=int(code==r['expected'] and value==r['expected_strength'])))
    write(OUT/'probes.csv',probes)
    breakdown=Counter((r['old_class']==r['replay_class'],r['replay_class']==r['new_class']) for r in rows if r['pair']=='paired' and r['old_class']!=r['new_class'])
    write(OUT/'disagreement_paths.csv',[dict(old_matches_replay=int(i),replay_matches_new=int(j),count=c) for (i,j),c in sorted(breakdown.items())])
    valid=[r for r in rows if r['pair']=='paired']
    fixed=[r for r in valid if r['inputs']=='same']
    groups={'paired':valid,'fixed':fixed,'fixed_ABC':[r for r in fixed if r['old_class'] in 'ABC'],
        'fixed_reviewed':[r for r in fixed if r['old_method'].startswith('重点')],
        'fixed_auto':[r for r in fixed if r['new_status']=='auto'],
        'fixed_flagged':[r for r in fixed if r['new_status']=='review']}
    for status in ('empty','added','edited','excluded'):
        groups[status]=[r for r in valid if r['inputs']==status]
    for level in sorted({r['unit'] for r in valid}):
        groups['paired_'+level]=[r for r in valid if r['unit']==level]
    metrics=[];matrices=[];labels=[]
    def score(tag,v,axis,keys,a,b,details=False):
        if not v:return
        cells=Counter((r[a],r[b]) for r in v)
        assert sum(cells.values())==len(v) and all(i in keys and j in keys for i,j in cells)
        n=len(v);hit=sum(cells[i,i] for i in keys)
        expected=0
        for i in keys:
            left=sum(cells[i,j] for j in keys)
            right=sum(cells[j,i] for j in keys)
            expected+=left*right
            if details:
                labels.append(dict(scope=tag,axis=axis,label=i,old=left,new=right,matched=cells[i,i],
                    old_retained=ratio(cells[i,i],left),new_from_same=ratio(cells[i,i],right)))
                matrices.append(dict(scope=tag,axis=axis,old=i,**{f'new_{j}':cells[i,j] for j in keys}))
        metrics.append(dict(scope=tag,axis=axis,n=n,matches=hit,disagree=n-hit,agreement=ratio(hit,n),kappa=ratio(n*hit-expected,n*n-expected)))
    for tag,v in groups.items():
        detailed=tag in ('paired','fixed')
        score(tag,v,'class',CLASSES,'old_class','new_class',detailed)
        score(tag,v,'strength',STRENGTH,'old_strength','new_strength',detailed)
        numeric=[r for r in v if r['old_strength'].isdigit() and r['new_strength'].isdigit()]
        score(tag,numeric,'numeric',STRENGTH[:-1],'old_strength','new_strength')
        same_ab=[r for r in v if r['old_class']==r['new_class'] and r['old_class'] in 'AB']
        score(tag,same_ab,'sub_same_AB',sorted({r[k] for r in same_ab for k in ('old_sub','new_sub')}),'old_sub','new_sub')
        old_ab=[r for r in v if r['old_class'] in 'AB']
        score(tag,old_ab,'sub_old_AB',sorted({r[k] for r in old_ab for k in ('old_sub','new_sub')}),'old_sub','new_sub')
        for r in v:
            r['from']=r['old_class']+r['old_strength'];r['to']=r['new_class']+r['new_strength']
        score(tag,v,'class_strength',sorted({r[k] for r in v for k in ('from','to')}),'from','to')
    score('old_input',valid,'class',CLASSES,'old_class','replay_class')
    score('input_only',valid,'class',CLASSES,'replay_class','new_class')
    score('input_only',valid,'strength',STRENGTH,'replay_strength','new_strength')
    write(OUT/'metrics.csv',metrics)
    for axis in ('class','strength'):
        write(OUT/(axis+'_matrix.csv'),[r for r in matrices if r['axis']==axis])
    write(OUT/'label_agreement.csv',labels)
    sizes={'AD':12,'BD':10,'CD':8,'switch':6,'other':6,'same_A':4,'same_B':4,'same_C':4,'same_D':6}
    chosen=sorted([u for k,n in sizes.items() for u in sorted([r['uid'] for r in fixed if r['transition']==k],key=key)[:n]],key=key)
    reviews=keyed(OUT/'reading.csv')
    assert chosen==list(reviews) and len(chosen)==60
    result=[]
    for u,r in reviews.items():
        x=old[u]['class'];y=new[u]['class'];t=r['reading']
        assert r['stratum']==transition(x,y)
        decision='unclear' if t=='?' else 'both' if x==y==t else 'old' if x==t else 'new' if y==t else 'neither'
        result.append(dict(**r,name=new[u]['name'],old_class=x,new_class=y,decision=decision,
            old_strength=old[u]['wording_strength'],new_strength=new[u]['wording_strength']))
    write(OUT/'review_comparison.csv',result)
    (OUT/'baseline.json').write_text(json.dumps(dict(previous=BASE,previous_files=old_hashes,current_files=new_hashes),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('previous',type=Path)
    compare(parser.parse_args().previous)
