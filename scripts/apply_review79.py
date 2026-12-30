"""Run stages 1, 2, 3 in order on the recorded baseline. No network calls."""
import csv,json,sys,copy
from pathlib import Path as P
from collections import Counter
def read(p):
    return json.loads(P(p).read_text(encoding='utf-8-sig'))
def save(p,a):
    P(p).write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def rows(p):
    with open(p,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def dump(p,a):
    with open(p,'w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(a[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(a)
    assert rows(p)==a
def unique(a,k):
    b={x[k]:x for x in a}
    assert len(a)==len(b)
    return b
plan=read('scripts/review79_edits.json')
n=int(sys.argv[1])
assert 1<=n<=3
uids=plan['batches'][n-1]
batch='EDIT79-20261230-0'+str(n)
date='2026-12-30'
S=P('SourceMetadata')
A=P('AdminMetadata')
D=P('Audit/20261230/revisit/review79')
out=S/'recheck_517'/batch
assert not out.exists()
tasks=unique(rows('TASKS.csv'),'uid')
assert len(tasks)==517 and not set(tasks)&set(uids)
review=unique(rows(D/'review79.csv'),'uid')
osaka=unique(rows(D/'osaka.csv'),'uid')
docs=unique(read(D/'osaka.json')['documents'],'id')
assert set(sum(plan['batches'],[]))=={u for u,r in review.items() if r['edit'] not in ('保留','維持')}|set(osaka)
obs=unique(rows(S/'observations.csv'),'uid')
adm=unique(rows(A/'municipalities.csv'),'uid')
assert len(obs)==1788 and obs.keys()==adm.keys()
src=rows(S/'sources.csv')
roles=rows(S/'source_roles.csv')
first=copy.deepcopy(obs)
oldsrc=copy.deepcopy(src)
oldroles=copy.deepcopy(roles)
files={p:read(p) for p in P('TextExamples').glob('*.json') if p.name[:2] in {u[:2] for u in uids}}
before=copy.deepcopy(files)
items=unique([x for f in files.values() for x in f['municipalities']],'municipality_code')
def counts(fs):
    return Counter(x['municipality_code'] for f in fs.values() for x in f['municipalities'] for t in x['paragraphs'] if t['kind']=='excerpt' and t['text'].strip())
out.mkdir(parents=True)
changes=[]
edges=[]
history=[]
def register(u,url,title,kind,note,method='保存済み調査記録の照合'):
    ids=[x['source_id'] for x in src if x['uid']==u and x['url']==url]
    if not ids:
        sid=u+'-S%04d'%(1+max(int(x['source_id'].split('-S')[1]) for x in src if x['uid']==u and x['source_id'].startswith(u+'-S')))
        src.append(dict(uid=u,source_id=sid,url=url))
    else:
        sid=ids[0]
    roles.append(dict(uid=u,source_id=sid,source_role=kind,source_title=title,verification_status='該当箇所のみ確認',checked_on=date,legacy_table=batch,legacy_row='',change_flag='1',change_description=note,acquisition_method=method,acquisition_date=''))
    return sid
for u in uids:
    x=items[u]
    r=obs[u]
    a=plan['items'][u]
    os=u in osaka
    assert x['municipality_name']==(osaka if os else review)[u]['name']
    assert len(u)==5 and u.isdigit()
    prior=dict(text=copy.deepcopy(x),observation=r.copy(),admin=adm[u].copy(),sources=[s for s in oldsrc if s['uid']==u],roles=[s for s in oldroles if s['uid']==u])
    old=[p for p in x['paragraphs'] if p['kind']=='excerpt']
    t=old[0]['text']
    reason=(osaka[u]['action'] if os else review[u]['edit'])+' '+a['note']
    sid=register(u,a['url'],a['title'],'review79_excerpt',reason)
    texts=a.get('text',[])
    if u=='03484':
        assert '調査を求められる' in t
        texts=[t.replace('調査を求められる','罰せられる')]
    if u=='14383':
        texts=[t.replace('GISで','GIS上で').replace('検索できます','検索ができます')]
    if u=='20219': texts=['埋蔵文化財照会・協議票']
    if u=='12427': texts=t.split('。 ')
    if u=='12427':
        texts=[v+'。' for v in texts[:-1]]+[texts[-1]]
        assert len(texts)==3
    if u=='10522': texts=[t.removeprefix('〔検索抄録〕'),'生涯学習課（中央公民館）']
    if u in ('08546','11365'):
        old[0]['text']=t.removeprefix('〔関連記載〕')
    replace=u in '03321 03484 09301 10522 12427 14383 20219 20388 23204 27223 28210 28221 27213 27232'.split()
    assert texts and all(texts)
    ps=[dict(kind='excerpt',text=v,source_id=sid,links=[dict(text=a['title'],url=a['url'])]) for v in texts]
    if replace:
        i=x['paragraphs'].index(old[0])
        x['paragraphs'][i:i+1]=ps
    else:
        x['paragraphs'].extend([dict(kind='source_title',text=a['title'],source_id=sid)]+ps)
    if os:
        b=osaka[u]
        target=b['receiver_uid']
        refs={}
        for key in b['evidence'].split():
            doc=docs[key]
            refs[key]=register(u,doc['url'],' '.join(doc['title'].split())[:140],'delegation_evidence',key+' '+b['role'])
        scope,limit,status={
          '27228':('調査（把握・周知・調整を含む）、遺物等整理・報告書作成','刊行後の遺物等の保管・保存を除く','府一覧・窓口確認、細目は規約案'),
          '27232':('調査（把握・周知・調整を含む）、遺物等整理・報告書作成','刊行後の遺物等の保管・保存を除く','告示101号第1条'),
          '27362':('埋蔵文化財行政の一部。遺跡の場所・届出等の窓口','個別規約の除外事項・開発協議条項との関係未確認','府一覧・町広報'),
          '27225':('文化財保護法に基づく埋蔵文化財事務、その他の市権限の埋蔵文化財事務','第2号のその他事務から出土遺物の保存・活用を除く','告示67号第1条')
        }.get(u,('','',''))
        if u!=target:
            edges.append(dict(delegator_uid=u,receiver_uid=target,start_date=b['start'],scheme='泉州南埋蔵文化財行政広域連携事業' if target=='27213' else '高石市・岸和田市',type='一部委託',scope=scope,exclusions=limit,basis=status,source_ids=' '.join(refs.values())))
        south=target=='27213'
        if south:
            refs['o11.1']=refs.get('o11.1') or register(u,docs['o11.1']['url'],docs['o11.1']['title'],'delegation_evidence','2026-04-01 移管')
        history.append(dict(previous_receiver_office='泉佐野市教育委員会文化財保護課分室' if south else '',transfer_date='2026-04-01' if south else '',transfer_type='教育委員会から市長部局へ移管・課名変更' if south else '受託後の変更は確認できず',uid=u,receiver_uid=target,start_date=b['start'],current_office=b['office'],history=b['history'],caveat=b['action'],source_ids=' '.join(refs.values())))
        x['delegation']=dict(receiver_uid=target,delegator_uids=[k for k,v in osaka.items() if v['receiver_uid']==target and k!=target] if u==target else [u],role=b['role'],start_date=b['start'],current_office=b['office'],history=b['history'],office_transfer_date=history[-1]['transfer_date'] or None,previous_receiver_office=history[-1]['previous_receiver_office'] or None,sources=refs)
        reason+=' '+b['office']+'。'+b['history']
        adm[u]['heritage_department_caveats']='旧記録：'+adm[u]['heritage_department_caveats']+' ／ '+reason
        adm[u]['article93_delegation_routing_caveats']+=' ／ '+b['role']+'。受付窓口 '+b['office']+'（委託範囲はdelegations.csv参照）。'
        if u=='27213':
            adm[u].update(heritage_department_affiliation='市長部局系',heritage_department_name='生活産業部文化財課',heritage_department_verification_status='2026-04-01移管確認')
        if u=='27228':
            adm[u].update(heritage_department_affiliation='未確認',heritage_department_name='',heritage_department_verification_status='委託元の組織と受託窓口を区別')
        adm[u]['checked_on']=date
    if u in ('03484','20388'):
        r.update(primary_title=a['title'],material_type='PDF',pdf_checked_on=date,pdf_pages='6' if u=='03484' else '1',pdf_title=a['title'],pdf_material_type='PDF',pdf_verification_status='紙面判読' if u=='03484' else '図中本文確認',original_source_status='該当箇所確認')
        x['source_catalog']['source_status']='該当箇所確認'
        for p in x['paragraphs']:
            if p['kind']=='source_type': p['text']='資料種別：PDF'
    x['paragraphs'].append(dict(kind='note',text=reason))
    active=[p['text'] for p in x['paragraphs'] if p['kind']=='excerpt']
    x['revision']=dict(batch=batch,checked_on=date,history=str(out/(u+'.json')),source_id=sid)
    r.update(original_excerpt='\n'.join(active),checked_on=date,change_flag='1',change_description=batch+' '+reason)
    save(out/(u+'.json'),dict(uid=u,base=plan['base'],prior=prior,source_id=sid,review_ref=a['ref'],reason=reason,checked_on=date,active=active))
    changes.append(dict(uid=u,name=x['municipality_name'],source_id=sid,mode='校訂' if replace else '追加',reason=reason,excerpts='\n'.join(texts),url=a['url']))
    assert read(out/(u+'.json'))['prior']==prior
assert counts(files).keys()==counts(before).keys()
assert {u for u in obs if obs[u]!=first[u]}==set(uids)
assert oldroles==roles[:len(oldroles)] and oldsrc==src[:len(oldsrc)]
keys={(s['uid'],s['source_id']) for s in src}
assert len(keys)==len(src) and all((s['uid'],s['source_id']) in keys for s in roles[len(oldroles):])
for p,f in files.items():
    assert all(x==y or x['municipality_code'] in uids for x,y in zip(f['municipalities'],before[p]['municipalities']))
    save(p,f)
    assert read(p)==f
dump(S/'sources.csv',src)
dump(S/'source_roles.csv',roles)
dump(S/'observations.csv',list(obs.values()))
dump(out/'changes.csv',changes)
if n==3:
    assert len(edges)==4 and len(history)==6
    dump(A/'delegations.csv',edges)
    dump(A/'delegation_history.csv',history)
    save(A/'delegations.json',dict(edges=edges,history=history))
    dump(A/'municipalities.csv',list(adm.values()))
print(batch,len(uids),sum(counts(files).values())-sum(counts(before).values()))
