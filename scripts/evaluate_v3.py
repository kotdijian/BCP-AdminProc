"""Frozen v2/v3 paired validation, Python 3.11+ standard library."""
import argparse,csv,json,hashlib,math,unicodedata,re
from pathlib import Path
from collections import Counter
import classify_text as v2
import classify_v3 as v3
from status_statistics import read,write

D=Path('Analysis/validation_v3')
SEED='BCP-20261231-validation-v1'
QUOTA={'A':20,'B':18,'C':12,'D_numeric':22,'D_NA':20,'U':8}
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
        strata[k].append(u)
    frame={k:len(us) for k,us in strata.items()}
    chosen={u:k for k,us in strata.items() for u in sorted(us,key=lambda u:rank(u,'select'))[:QUOTA[k]]}
    assert Counter(chosen.values())==Counter(QUOTA)
    ids=sorted(chosen,key=lambda u:rank(u,'blind'))
    assert len({fingerprint(items[u]) for u in ids})==len(ids) and not (set(ids)&used)
    return items,chosen,frame,ids,rows

def signature():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (Path('scripts/classify_text.py'),Path('scripts/classify_v3.py'),Path('Analysis/classification.csv'),Path('Analysis/validation/reading.csv'))}
