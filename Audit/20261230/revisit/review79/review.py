"""Run from repository root with optional batch number 1..8."""
import csv, json, sys, hashlib
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from process import read, initial, excerpts
base='83c5b288e6ac01ab5272ede857659f647d1cd09d'
target=read(here.parent/'unmatched.csv')
assert len(target)==len(set(r['uid'] for r in target))==79
def review(n):
    f=here/f'R{n:02}'
    log=json.loads(f.with_suffix('.json').read_text())
    plan=target[(n-1)*10:n*10]
    assert log['baseline']==base and [r['uid'] for r in log['records']]==[x['uid'] for x in plan]
    output=[]
    for r,x in zip(log['records'],plan):
        u=r['uid']
        old=next(t for t in json.loads((here.parent/(x['batch'][-2:]+'.json')).read_text())['records'] if t['uid']==u)
        assert old['paragraph_hashes']==[hashlib.sha256(p['text'].encode()).hexdigest() for p in excerpts(initial[u][3])]
        assert len(r['segments'])==len(old['paragraph_hashes'])
        assert r['category'] in ['形式差','実質差','判定不能']
        assert r['reason'] and r['queries']
        links={q['key']+'.'+str(h['rank']):h['url'] for q in r['queries'] for h in q['hits']}
        assert all(links[d['id'].split('/')[0]]==d['url'] for d in r['documents'])
        output.append(dict(uid=u,prefecture=x['prefecture'],name=x['name'],category=r['category'],basis=r['reason'],edit=r['edit'],governance=r['governance'],prior=x['batch'],source_ids=x['source_ids'],prior_review=x['review'],log=f.name+'.json'))
    save(f.with_suffix('.csv'),output)
    return output
def save(f,rows):
    with f.open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
if __name__=='__main__':
    if len(sys.argv)>1:rows=review(int(sys.argv[1]))
    else:
        rows=[r for n in range(1,9) for r in review(n)]
        save(here/'review79.csv',rows)
        save(here/'pending.csv',[r for r in rows if r['category']=='判定不能'])
    print(Counter(r['category'] for r in rows))
