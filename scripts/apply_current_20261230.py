"""Apply to 495aa7d only. Run offline from the repository root."""
import csv, json, copy
from pathlib import Path as P
base='495aa7d8312e593b91ea4a90d313f74dfc900e99'
date='2026-12-30'
batch='CURRENT-20261230'
S=P('SourceMetadata')
C=P('Audit/20261230/revisit/review79/check53')
dest=S/'recheck_517'/batch
dest.mkdir()
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def dump(p,v):
 with open(p,'w',encoding='utf-8-sig' if p==C/'status.csv' else 'utf-8',newline='') as f:
  w=csv.DictWriter(f,list(v[0]),lineterminator='\r\n' if p==C/'status.csv' else '\n')
  w.writeheader();w.writerows(v)
 assert rows(p)==v
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
adm=P('AdminMetadata/municipalities.csv')
src=rows(S/'sources.csv');roles=rows(S/'source_roles.csv')
obs={r['uid']:r for r in rows(S/'observations.csv')}
org={r['uid']:r for r in rows(adm)}
assert len(obs)==len(org)==1788
state=rows(C/'status.csv')
hist=[]
def add(url,title,role,method='公式掲載資料の本文・索引本文'):
 sid=next((r['source_id'] for r in src if r['uid']==u and r['url']==url),None)
 if not sid:
  sid=u+'-S%04d'%(1+max(int(r['source_id'][-4:]) for r in src if r['uid']==u))
  src.append(dict(uid=u,source_id=sid,url=url))
 roles.append(dict(uid=u,source_id=sid,source_role=role,source_title=title,verification_status='該当箇所確認',checked_on=date,legacy_table=batch,legacy_row='',change_flag='1',change_description=note,acquisition_method=method,acquisition_date=''))
 return sid
def url(sid):return next(r['url'] for r in src if r['source_id']==sid)
for u in ['04302','13214','20219','28221','37206']:
 p=next(P('TextExamples').glob(u[:2]+'_*.json'))
 j=json.loads(p.read_text())
 x=next(x for x in j['municipalities'] if x['municipality_code']==u)
 o=obs[u];g=org[u];ps=x['paragraphs'];e=[y for y in ps if y['kind']=='excerpt']
 prior=copy.deepcopy(dict(text=x,observation=o,admin=g,sources=[r for r in src if r['uid']==u],roles=[r for r in roles if r['uid']==u]))
 old=u+'-S0001';refs=[];period='';scope='担当部局';status='現状';source=old
 if u=='04302':
  scope='町の調査方針';before='初回URLのページ指定58と抽出記録15の差';now='同じ令和6年度版で同文確認'
  period='令和6年度版'
  note='登録PDFの「文化財の保護・整備」③、取得行531で同文。ページ指定差は資料位置の問題。令和7・8年度版の同文継続は未確認。一般の個別照会案内には使用しない。'
  title='令和6年度 七ヶ宿町の教育'
  source=add(url(old).split('#')[0],title,'verified_excerpt','同一PDF内検索')
  ps[0].update(text=title,source_id=source,links=[dict(text=title,url=url(source))])
  ps[1]['text']='教育関係資料／文化財の保護・整備③'
  e[0].update(source_id=source,temporal_status='context')
  o.update(primary_title=title,primary_source_id=source,pdf_title=title,pdf_checked_on=date,pdf_pages='',pdf_verification_status='同一PDF本文一致・ページ番号留保',original_source_status='関連記載のみ・本文一致')
  x['source_catalog']['source_status']='関連記載のみ・本文一致'
  refs.append(add('https://www.town.shichikashuku.miyagi.jp/town/admin.html','七ヶ宿町 行政情報・年度別掲載一覧','version_index'))
  status='関連資料'
 elif u=='13214':
  scope='該否確認FAQ';period='2026-09-15';old=u+'-S0003'
  before=e[-1]['text'];assert '内部リンク' in before
  now='ふるさと文化財課に直接該当地の住所をお問い合わせいただくか、下記リンクより国分寺市内の周知の埋蔵文化財包蔵地（遺跡範囲）をご確認ください。'
  note='市FAQ 1006356の更新日表示がある回答を現状とした。住所照会と地図参照の選択は共通。初回記録の掲載期間は不詳で、改定日は推定しない。境界付近の要請は別ページ。'
  source=add(url(old),ps[-2]['text'],'current_excerpt','市FAQの検索索引本文')
  e[-1].update(text=now,source_id=source,temporal_status='current',source_updated_on=period)
 elif u=='20219':
  before='教育課文化財係（2021年度審議会事務局・様式返信欄）'
  now='企画振興部文化・スポーツ振興課文化振興係'
  period='令和6年度組織改編以降'
  note='市の組織資料では生涯学習課からの移管を補助執行と説明。教育委員会の権限移譲とは扱わない。同一様式の返信欄は教育課文化財係。実際の返信分担は不明。'
  old=add('https://www.city.tomi.nagano.jp/file/135743.pdf#page=1','令和3年度文化財保護審議会','former_department')
  refs=[add('https://www.city.tomi.nagano.jp/file/146973.pdf#page=11','令和6年度組織体制の説明・補助執行','department_change'),u+'-S0001']
  source=add('https://www.city.tomi.nagano.jp/file/183770.pdf#page=1','各課業務一覧・埋蔵文化財','current_department')
  g.update(heritage_department_affiliation='首長部局系',heritage_department_name=now)
 elif u=='28221':
  old=u+'-S0002';before='旧篠山市教育委員会地域文化課';now='教育委員会文化財課文化財係';period='2026-06-12'
  note='市の照会案内と2026年公表の担当表記を採用。旧市資料の発行年、課名の変更日は不詳。'
  refs=[u+'-S0001',add('https://www.city.tambasasayama.lg.jp/material/files/group/165/r0805sosikizukikouzu.pdf#page=2','令和8年市電話一覧','current_department')]
  source=add('https://www.city.tambasasayama.lg.jp/soshikikarasagasu/shinbunkazai/joseikin/24023.html','教育委員会文化財課文化財係の表示（助成事業）','current_department')
  g.update(heritage_department_affiliation='教育委員会系',heritage_department_name=now)
 else:
  before='教育委員会事務局文化振興課文化財係（合併協議会だより）';now='教育委員会事務局生涯学習課';period='2026-02-02の市表示・県の担当課一覧'
  note='市の文化財情報と香川県の埋蔵文化財手続案内・市町担当課一覧で照合。旧市案内の事前照会の強度を現状へ引き継がない。県の案内を市の発言として扱わない。'
  source=add('https://www.pref.kagawa.lg.jp/_res/projects/default_project/_page_/001/020/678/sichoubunkazaishukannka.pdf#page=1','香川県 市町の文化財担当課','current_department')
  refs=[add('https://www.city.sanuki.lg.jp/soshiki/shogaigakushu/gyomu/11/1/2217.html','文化財情報｜生涯学習課','current_department'),add('https://www.pref.kagawa.lg.jp/kenkyoui/shogaigakushu/bunkazai/maizoutoriatukai.html','香川県 埋蔵文化財の取扱いと手続き','prefecture_guidance')]
  e[0].update(temporal_status='historical',source_id=old)
  g.update(heritage_department_affiliation='教育委員会系',heritage_department_name=now)
 if scope=='担当部局':
  g.update(heritage_department_caveats=note,heritage_department_verification_status='担当組織確認・権限判定は別',checked_on=date)
 if u in ('04302','13214'):
  row=next(v for v in state if v['uid']==u)
  row.update(status='本文一致' if u=='04302' else '文言差確認・現行反映',action='照合完了',note=note)
  if u=='04302':row['same_url']='1'
 record=dict(uid=u,name=x['municipality_name'],scope=scope,prior=before,prior_source_id=old,adopted=now,source_period=period,adopted_source_id=source,other_sources='|'.join(refs),status=status,note=note)
 hist.append(record)
 x['temporal_review']=dict(batch=batch,checked_on=date,scope=scope,adopted=now,source_id=source,source_period=period,status=status,note=note,history=str(dest/(u+'.json')))
 o.update(original_excerpt='\n'.join(y['text'] for y in e),change_flag='1',change_description=batch+' '+note,checked_on=date)
 save(dest/(u+'.json'),dict(base=base,prior=prior,change=record))
 save(p,j)
assert len({x['source_id'] for x in src})==len(src)
assert all(x['source_id'] in {s['source_id'] for s in src if s['uid']==x['uid']} for x in roles if x['legacy_table']==batch)
for path,vs in [(S/'sources.csv',src),(S/'source_roles.csv',roles),(S/'observations.csv',list(obs.values())),(adm,list(org.values())),(C/'status.csv',state),(dest/'changes.csv',hist)]:dump(path,vs)
