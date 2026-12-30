"""Prepare anonymous text batches without loading any predictions."""
import hashlib, json, csv, sys
from pathlib import Path


def digest(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def packets():
    texts = {}
    hashes = json.loads(Path('Analysis/manifest.json').read_text())['inputs']
    for file in sorted(Path('TextExamples').glob('[0-9][0-9]_*.json')):
        assert hashlib.sha256(file.read_bytes()).hexdigest()==hashes[file.name]
        data=json.loads(file.read_text(encoding='utf-8-sig'))
        for u, ps in [(file.name[:2]+'000',data['prefecture_materials'])]+[
                (m['municipality_code'],m['paragraphs']) for m in data['municipalities']]:
            assert u not in texts and len(u)==5
            texts[u]=tuple(p['text'] for p in ps if p['kind']=='excerpt' and p['text'].strip()
                           and p.get('temporal_status','unspecified') in ('current','unspecified'))
    assert len(texts)==1788
    with open('TASKS.csv',encoding='utf-8-sig') as f:
        hold={r['uid'] for r in csv.DictReader(f) if r['status']!='done'}
    assert len(hold)==18 and not any(texts[u] for u in hold)
    unique=sorted(set(texts.values())-{()},key=lambda t:digest('packet1'+json.dumps(t,ensure_ascii=False)))
    return texts,hold,{t:(i%3+1,i//3+1) for i,t in enumerate(unique)}


if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    _,_,keys=packets()
    for batch in (1,2,3):
        rows=[list(t) for t,(b,i) in keys.items() if b==batch]
        (dest/f'{batch}.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
        print(batch,len(rows),sum(len(''.join(x)) for x in rows))
