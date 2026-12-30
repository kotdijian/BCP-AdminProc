from pathlib import Path
import sys,csv,json,hashlib
if not __debug__:raise RuntimeError('Run without -O')
from status_statistics import read,dataset
from collections import Counter
items,hashes,meta,hold,n=dataset()
a=read('Analysis/classification.csv');b=read('Analysis/classification_details.csv')
assert len(a)==len(set(r['uid'] for r in a))==len(items)
assert {r['uid'] for r in a if r['status']=='hold'}==set(hold)
assert all(not r['wording_strength'] and not r['class'] for r in a if r['uid'] in hold)
assert all(r['uid'] not in hold for r in b)
for r in b:
 p=items[r['uid']][int(r['paragraph'])-1]
 assert p['kind']=='excerpt' and p['text'][int(r['start']):int(r['end'])]==r['evidence']
 assert p.get('temporal_status') not in ('context','historical')
for name in ('classification_by_prefecture','source_status_by_prefecture'):
 v=read('Analysis/'+name+'.csv')
 assert len(v)==47 and sum(int(t['total']) for t in v)==len(items)-47 and sum(int(t['held']) for t in v)==len(hold)
assert sum(int(t['total']) for t in read('Analysis/class_strength_summary.csv'))==len(items)-len(hold)
assert sum(int(t['active_excerpts'])+int(t['excluded_excerpts']) for t in a)==sum(n.values())
m=json.loads(Path('Analysis/manifest.json').read_text())
assert m['inputs']==hashes and m['hold']==hold
assert hashlib.sha256(Path('scripts/classify_text.py').read_bytes()).hexdigest()==m['code_sha256']
for k,v in m['outputs'].items():assert hashlib.sha256(Path('Analysis',k).read_bytes()).hexdigest()==v
print('verified',len(a),len(b),Counter(x['status'] for x in a))
