from process import *
allrows=[r for i in range(1,24) for r in json.loads((HERE/f'{i:02}.json').read_text())['records']]
pending=[r for r in allrows if not any(d['lines'] for d in r['documents'])]
assert len(pending)==13
def check(f,write=False):
    rows=json.loads((HERE/(f+'.json')).read_text())['records']
    target=pending[:10] if f=='retry01' else pending[10:]
    assert [r['uid'] for r in rows]==[r['uid'] for r in target]
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(['uid','name','searches','requests','returned','matched','review'])
    for r,old in zip(rows,target):
        docs=r['documents']
        for d in docs:
            v=d['via']
            if v=='retry_find':assert d['url'] in [x['url'] for x in old['documents']]
            else:assert any(h['key']==v.removeprefix('prior_') and h['url']==d['url'] for q in (old if v.startswith('prior_') else r)['queries'] for h in q['hits'])
        w.writerow([r['uid'],r['name'],len(r['queries']),len(docs),sum(bool(d['lines']) for d in docs),len({i for d in docs for i in d['hits']}),r['review']])
    p=HERE/(f+'.csv')
    if write:p.write_text(buf.getvalue())
    assert p.read_text()==buf.getvalue()
    return rows
if __name__=='__main__':check(sys.argv[1],True)
