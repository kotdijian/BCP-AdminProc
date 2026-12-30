"""Deterministic candidate generator. Python 3.10+, standard library only."""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path

RULESET = 'national-3.1'
# Explicit exclusions only. No per-municipality class overrides.
HOLD = {'01221': 'R1', '01392': 'R1', '01483': 'R1', '01512': 'R1', '01584': 'R1', '01608': 'R1', '01661': 'R1', '02367': 'M3', '02424': 'M3', '20307': 'R1', '20404': 'R1', '20602': 'R1', '21507': 'R1', '30382': 'R1', '33586': 'R1', '40609': 'M4', '41209': 'R1', '41441': 'R1'}
CONDITIONS = {
 'A1':r'内[・]?外(?:を問わず|に関わらず|にかかわらず)|有無に(?:関わらず|かかわらず)|包蔵地外であっても|区域外であっても|内外にかかわらず|内外に関わらず|範囲外であっても|区域外でも|範囲外でも|包蔵地外でも|すべての(?:工事|開発|土地)|全件',
 'B1':r'(?:包蔵地|遺跡|区域|範囲)[」)]?内(?:の(?:場合|工事|土地|開発)|で(?:の|工事|開発|、|土木|建築)|に(?:該当する場合|所在する場合)|である場合)|事業地内に包蔵地がある',
 'B2':r'近接|境界|隣接|周辺|付近|[0-9]+(?:m|メートル)以内|指定地域',
 'B3':r'判断.{0,7}(?:難|迷|できな|困難)|明確でない|不明確|判定できない|判別がつか|判断がつか|判然としない|不明な場合|わからない|分からない|判別.{0,4}難',
 'B4':r'面積.{0,12}[0-9]|平方メートル|m2|掘削深|開発許可|太陽光|集合住宅|([0-9]+)(?:ha|ヘクタール)',
 'B5':r'不動産|取引|売買|正式.{0,4}回答|証明書|重要事項説明',
}
DEVELOP=r'工事|開発|建築|建設|造成|建替|建て替|事業計画'
CONTACT=r'照会|問[い]?合[わ]?せ|問いあわせ|お尋ね|相談|(?:窓口|電話|担当課|委員会|課|資料館|博物館|センター)(?:まで|にて|へ|に|で|までに|を通じて)[、]?ご?確認|連絡'
LATER=r'届出|届け出|通知書|発掘調査|保存協議|添付書類|提出|発見した'
MAP=r'遺跡地図|分布図|遺跡図|包蔵地図|文化財地図|マップ|GIS|地図情報|ウェブ|ホームページ|地図で|地図上|地図を参照|公開地図'
SELF=r'自己判断|ご自身|自ら確認|各自|自己確認|確認できます|確認することができます'
SCOPE=r'埋蔵文化財|遺跡|包蔵地|該当|該否|所在|有無'
# Patterns identify distinct acts: checking presence, explaining a channel, and
# carrying out statutory procedures once presence is known.
PURPOSE = r'有無|該否|該当.{0,6}か|かどうか|か否か|範囲内か|あるか|所在確認|所在の確認|存在するか|照会|照合'
POST = r'遺跡がある土地|発見した|発見された|出土した|工事(?:実施)?中|中止し|判明した(?:後|場合)|所在する場合|所在している場合|該当した場合|確認された場合|照会の結果|取扱いについて協議|保存のため|保存協議'
FILING = r'届出|届け出|届を|通知書|発掘調査|発掘届|試掘調査|第9[34]条|許可を|提出しなければ'
CHANNEL = r'照会の際|照会する(?:際|場合)|照会を希望|確認したい場合|照会したい|確認する場合|を調べたい|問合せの際'
OFFICE = r'担当|課|係|窓口|教育委員会|資料館|博物館|センター|事務所|電話|ファクス|FAX|メール'
ASK = r'照会|問[い]?合[わ]?せ|問いあわせ|お尋ね|相談|おたずね|連絡|お越し|お申し出|お知らせください'
WORK = DEVELOP + r'|事業箇所|計画・立案段階|事業の企画|事業の計画|家を建|建物を建|建物の新築|造成|土地を掘|土地を改変|事業を計画|事業を行|計画段階|事業予定地|事業者は|工事予定地'
MAP_RX = MAP + r'|分布地図|地図を閲覧|地図を確認|地図の閲覧|下記のページ|下記のリンク先|遺跡分布地図|文化財分布|地理情報|インターネット|県の.{0,6}サイト|Web|WEB|ウェブ|公開図|包蔵地外リスト'
CONDITIONS.update({
 'A1': CONDITIONS['A1']+r'|工事ごとに|全ての土地|全ての事業|所在地に(?:関わらず|かかわらず)|範囲内外|内・外を問わず|区域の内外|場所を問わず|全ての(?:工事|開発|土地)|遺跡のない場所でも',
 'B1': CONDITIONS['B1']+r'|包蔵地がある[、場]|遺跡内の場合|地図.{0,20}該当(?:した|する)場合',
 'B1': CONDITIONS['B1']+r'|(?:包蔵地|遺跡)(?:内や|およびそれに隣接|及びその隣接|及び隣接|内及び|に該当する際)|包蔵地に該当する(?:土地|場合)|一覧.{0,16}該当する場合',
 'B2': CONDITIONS['B2']+r'|行政指導範囲|近くにある|近い場合|近傍|近隣|隣り合|リストに掲載がない',
 'B3': CONDITIONS['B3']+r'|判断しづら|判断がつきにく|判定が難|不詳の場合|判明しない|判断.{0,8}つか|不確かな場合|はっきりしない|不明の[場な]|判らない',
 'B4': CONDITIONS['B4']+r'|農地転用|農転|掘削を伴う|広大な範囲|一定面積|大規模|特定事業|一定規模|小規模|宅地分譲|指導要綱に該当|要項の適用|[0-9]+坪',
 'B5': CONDITIONS['B5']+r'|(?:書面|紙面).{0,7}回答|詳細な(?:場所|範囲|位置|確認)|内容の詳細|詳しいことをお知り|最新の状況|詳細な情報について|詳細・最新|正確な(?:位置|範囲|有無|遺跡)|文書.{0,6}回答.{0,6}(?:希望|必要)',
})

def has(rx,s):
    return bool(re.search(rx,s))

def force(s):
    # Restrict modal expressions to the inquiry, not preservation, documents or deadlines.
    s=re.sub(r'必ずしも|必要事項|必要書類|必要な書類|必要な手続き|必要に応じて|必要となる場合|できる限り早く','',s)
    s=re.sub(r'(?:保存|保護|活用).{0,14}望まし[いく]','',s)
    if has(r'照会.{0,4}不要|照会.{0,4}必要.{0,3}(?:ない|ありません)|問合せ不要',s):
        return 'NA'
    if has(r'必ず|しなければなら|要照会|照会義務|(?:照会|相談|お問い合わせ|問合せ|協議|確認|連絡)(?:をしていただく|していただく|する|が|の|をする|を行う|いただく|することが|がどうしても|を行うことが|することを|のための届出が)必要|照会を要する',s):
        return 3
    if has(r'お勧め|おすすめ|推奨|望まし|なるべく(?!早)|できる限り(?!早)',s):
        return 1
    if has(r'照会をいただき|ください|下さい|願い|ねがい|すること$|照会の上|するように|行っていただ|いただきますよう|されたい|照会するものとする|問合せること|照会を行うこと',s):
        return 2
    if has(r'できる|できます|可能です|受け付け|受付け|承り|いただけます|対応いたします',s):
        return 0
    return 'NA'

def sentence(s,prev=''):
    def emit(code,n='NA',reason=''):
        return [dict(code=code,strength=n,review=reason)]
    def uncertain(reason,n='NA'):
        return emit('D',n,reason)
    if not s:
        return []
    explicit=has(PURPOSE,s)
    if has('文化財.{0,8}に関すること|主な業務内容|留意点については',s) and not has(r'包蔵地|埋蔵文化財|遺跡|照会',s):
        return []
    if has('周辺.{0,10}地図|地図.{0,8}周辺',s) and has('添付|地番|明記|示し',s):
        return uncertain('添付図面の記載')
    if has('受付フォーム|申請フォーム',s) and not has('計画|工事|開発|必要|該当|照会してください',s):
        return uncertain('フォームの案内')
    if has('照会|問[い]?合[わ]?せ',s) and has('対応しています|対応しております|受け付けています',s) and not has('ください|必ず',s):
        return uncertain('行政への照会受付',0)
    if has('地図|マップ|GIS',s) and has('ご確認いただくか|確認するか|閲覧することができます|を確認するか',s) and has(ASK,s) and not has('必ず|難しい|不明',s):
        return emit('C',0,'地図と個別照会の選択')
    if has('地図|分布図',s) and has('閲覧し.{0,3}確認|冊子|パンフレット',s) and has('確認',s) and not has('必ず|目安|参考',s):
        return emit('C',0,'配布・備付資料の自己閲覧')
    if has('有無|該当|範囲',prev) and has('不明確|文書による回答',s) and has('文書を提出',s):
        keys=[k for k in ('B3','B5') if has(CONDITIONS[k],s)]
        if keys:return [dict(code=k,strength=2,review='書面による所在照会') for k in keys]
    if has(POST,s) and not has(r'有無.{0,8}(?:照会|確認)|該当するか|かどうか',s):
        return uncertain('判明後の処理')
    if has(r'照会件数|事務分掌|件の照会|調査実績|照会に回答',s):
        return uncertain('事業実績・所掌')
    if has(r'手続|届出|発掘|試掘|協議|保存|不要',s) and 'ので、' in s:
        tail=s.rsplit('ので、',1)[1]
        if has(ASK,tail) and has(WORK,tail):
            s=tail
    # Advisory language about consultation counts only for a presence check.
    consult=has('協議',s) and has(r'有無|所在確認|該当するか|該否|あるか',s)
    request_form=has('確認依頼書|照会依頼書|照会書|照会票',s) and has(WORK,s) and has('提出|確認を行',s)
    if has('確認する場合|確認される場合',s) and has('正確な|詳細な',s):
        s=re.sub(r'(正確な|詳細な)(範囲|確認|情報).{0,16}必要',r'\1\2',s)
    direct=has(ASK,s) or consult or request_form or (has(OFFICE,s) and has(r'確認|お伝え|お持ち',s))
    if has('位置図|送信|添付|持参|メール',s) and has('問い合わせ受付表|照会依頼',s) and not has('照会してください',s):
        return uncertain('受付方法')
    if has(FILING,s) and not (consult or request_form or has(r'有無の確認について.{0,20}届け出',s)):
        return uncertain('届出・発掘等の手続')
    if has(r'該当する場合|範囲内で|遺跡内で|包蔵地内で',s) and has(r'取扱|手続|協議|調整',s) and not explicit:
        return uncertain('該当後手続')
    if not has('(?:照会|問[い]?合[わ]?せ)(?:して|をお願い|ください)',s) and has(r'照会を希望|照会の際|照会する際|記入|添付|持参|返信|手数料|必要事項|位置図|送付|予約|書類を|照会用紙',s) and not request_form:
        return uncertain('照会方法と対象の分離',2 if has(r'(?:照会|問[い]?合[わ]?せ)してください',s) else 'NA')
    map_ref=has(MAP_RX,s) or (has(MAP_RX,prev) and has(r'同図|この地図|同サイト|赤い網掛け|該当していなければ',s))
    self_check=map_ref and has(r'確認でき|確認することができ|確認いただ|お調べ|参照ください|確認して|確認ください|検索をして|検索でき|判断できる|ご覧ください|閲覧でき|手続きは不要|網掛け',s)
    choice=has(r'いただくか|または|又は|もしくは|確認するか|希望の方',s)
    conditions=[k for k,v in CONDITIONS.items() if has(v,s)]
    if self_check and not conditions and (not direct or choice) and not has('あくまで|目安|概略|参考|必ず.{0,14}問い合わせ',s):
        return emit('C',0,'自己確認の完結性')
    if not direct and has('土木工事|開発|農地転用',s) and has('確認',s):
        return uncertain('該否の確認主体が不明')
    if not direct:
        if has(r'(?:照会|包蔵地の確認).{0,20}受付',s):
            return uncertain('受付方法',0)
        if has(r'地図|確認|調査|協議|包蔵地|遺跡|文化財|法令|該当|手続',s):
            return uncertain('対象又は判断主体が不明')
        return []
    if has(r'問い合わせ先|問合せ先|連絡先',s) and not has('お問|ご連絡|照会|相談|確認ください',s):
        return uncertain('連絡先のみ')
    if has(r'問合せ.{0,8}できません|電話.{0,10}お断り|受付.{0,4}ません',s):
        return uncertain('手段の制限')
    # A leading predicate in the preceding sentence may govern the next request.
    ctx=bool(prev and has(PURPOSE+'|確認|判断|開発を|工事を',prev)
             and not has(POST+'|'+FILING,prev) and not has(ASK,prev) and not has('受付|事務|事業実績',prev)
             and not has(WORK,s) and not conditions and not has(CHANNEL,s))
    subject=prev+s if ctx else s
    if has('照会できる|照会可能|受け付け|担当窓口|問合せも可能',s) and not has('ください|必要|必ず',s):
        return uncertain('照会手段の情報',0)
    if ctx:
        conditions=[k for k,v in CONDITIONS.items() if has(v,subject)]
    n=force(s)
    if has('詳細|正確',s) and has('必要な場合|必要な際',s) and has('ください|下さい',s) and '必ず' not in s:
        n=2
    if '照会の上、必要に応じ' in s:
        n=2
    if has('該当している場合|該当した場合',s) and has('相談',s) and not explicit:
        return uncertain('該当後の相談')
    if has(CHANNEL,s) and not conditions:
        return uncertain('照会する場合の受付方法',n)
    if n in ('NA',0):
        return uncertain('対象又は要請が不明',n)
    if has(r'地図.{0,8}用意|書類が必要|回答期限|送信|照会の場合|照会にあたって',s):
        return uncertain('手段の指定')
    if 'B4' in conditions and has('太陽光|集合住宅',subject) and has(r'など|等の工事|や|「.+」「',subject) and not has('以上|超え|大規模開発の場合',subject):
        conditions.remove('B4')
    if 'B4' in conditions and 'A1' in conditions:
        conditions.remove('A1')
    if 'A1' in conditions and 'B1' in conditions:
        conditions.remove('B1')
    if 'B5' in conditions and has('開発や|や開発|土木工事、',subject) and not has('目的|資料とする',subject):
        conditions.append('A2')
    if 'B5' in conditions and has('各種開発|開発事業の計画|建築や開発',subject) and not has('書面|詳細|目的',subject) and 'A2' not in conditions:
        conditions.append('A2')
    if not conditions and has(WORK,subject):
        conditions=['A2']
    if not conditions:
        return uncertain('対象の限定不明',n)
    note='直前文を参照' if ctx else '複数条件' if len(conditions)>1 else ''
    return [dict(code=c,strength=n,review=note) for c in conditions]

def classify(uid,paragraphs):
    if uid in HOLD:
        return dict(uid=uid,group='',strength='',review=False,details=[],omitted=[],hold=HOLD[uid])
    matches=[];omitted=[]
    prev='';source=None;location=None
    for i,p in enumerate(paragraphs,1):
        if p['kind']!='excerpt':
            if p['kind'] in ('source_title','subheading','note'):
                prev='';location=None
            continue
        if not p['text'].strip():continue
        status=p.get('temporal_status','unspecified')
        if status not in ('current','unspecified'):
            omitted.append([i,status]);prev='';location=None
            continue
        sid=p.get('source_id') or tuple(t.get('url') for t in p.get('links',[]))
        if source!=sid:
            prev='';location=None
        source=sid
        for m in re.finditer(r'[^。！？\n]+',p['text']):
            segment=re.sub(r'\s+','',unicodedata.normalize('NFKC',m.group()))
            if not segment:continue
            if has(r'〔略〕|〔前略〕',segment):
                prev='';location=None
            for item in sentence(segment,prev):
                if item['review']=='直前文を参照':
                    item['review']+=f' {location}'
                matches.append(dict(**item,paragraph=i,start=m.start(),end=m.end(),
                                    evidence=m.group(),source_id=p.get('source_id'),temporal_status=status))
            prev=segment
            location=f'{i}:{m.start()}-{m.end()}'
    groups={x['code'][0] for x in matches}
    main=next((g for g in 'ABCD' if g in groups),'U')
    if main=='C' and any(has('おおまか|参考.{0,5}程度|概略|目安',d['evidence']) for d in matches if d['code']=='C'):
        # Map is described as approximate; do not infer self-service.
        for d in matches:
            if d['code']=='C':d.update(code='D',strength='NA',review='地図は概略のみ')
        main='D'
    strengths={m['strength'] for m in matches if m['code'][0]==main}
    if main=='D' and len(strengths)>1:strengths.discard('NA')
    review=(main in ('C','D','U') or len(strengths)>1 or {'A','C'}<=groups
            or any(x['review'] for x in matches if x['code'][0]==main))
    return dict(uid=uid,group=main,strength=next(iter(strengths)) if len(strengths)==1 else 'NA',
                review=review,details=matches,omitted=omitted)

def inputs(root):
    files=sorted(root.glob('[0-9][0-9]_*.json'))
    if [p.name[:2] for p in files]!=[f'{i:02}' for i in range(1,48)]:raise ValueError('都道府県ファイルの欠落・重複')
    items={};hashes={}
    for f in files:
        raw=f.read_bytes();hashes[f.name]=hashlib.sha256(raw).hexdigest()
        obj=json.loads(raw.decode('utf-8-sig'))
        for uid,ps in [(f.name[:2]+'000',obj['prefecture_materials'])]+[(x['municipality_code'],x['paragraphs']) for x in obj['municipalities']]:
            if not re.fullmatch('[0-9]{5}',uid) or uid[:2]!=f.name[:2] or uid in items:raise ValueError(uid)
            items[uid]=ps
    if len(items)!=1788:raise ValueError('自治体数が基準版と不一致')
    return items,hashes

def export(root,destination):
    import csv
    from collections import Counter
    items,hashes=inputs(root)
    assert HOLD.keys()<=items.keys()
    meta={}
    for f in sorted(root.glob('[0-9][0-9]_*.json')):
        obj=json.loads(f.read_text(encoding='utf-8-sig'))
        meta[f.name[:2]+'000']=(obj['prefecture_name'],'都道府県')
        for m in obj['municipalities']:
            meta[m['municipality_code']]=(m['municipality_name'],m['municipality_type'])
    def save(name,rows):
        with (destination/name).open('w',encoding='utf-8',newline='') as file:
            w=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader();w.writerows(rows)
    destination.mkdir(parents=True,exist_ok=True)
    reps=[];details=[]
    for u,ps in sorted(items.items()):
        x=classify(u,ps)
        active=[p for p in ps if p['kind']=='excerpt' and p['text'].strip() and p.get('temporal_status','unspecified') in ('current','unspecified')]
        if u in HOLD:assert not active
        cls=x['group']
        codes=sorted({m['code'] for m in x['details'] if m['code'][0]==cls and len(m['code'])==2})
        flag='hold' if u in HOLD else 'no_excerpt' if not active and not x['omitted'] else 'review' if x['review'] else 'auto'
        reasons=set(m['review'] for m in x['details'] if m['review'] and m['code'][0]==cls)
        if flag=='hold':reasons.add(HOLD[u])
        if flag=='no_excerpt':reasons.add('確認範囲で採録なし')
        if cls=='U' and flag=='review':reasons.add('現状の判定根拠不足')
        if flag=='review' and any(m['code']=='C' for m in x['details']) and any(m['code'].startswith('A') for m in x['details']):reasons.add('一般要請と地図利用が併存')
        if flag=='review' and not reasons:reasons.add('条件・強度の併存')
        if cls in ('A','B') and x['strength']=='NA':reasons.add('代表強度複数・明細参照')
        values=sorted({str(d['strength']) for d in x['details'] if d['code'][0]==cls and d['strength']!='NA'})
        reps.append(dict(uid=u,name=meta[u][0],unit=meta[u][1],analysis_id=u+'-A0001',**{'class':cls},subclass='|'.join(codes),wording_strength=x['strength'],observed_strengths='|'.join(values),status=flag,reason='|'.join(sorted(reasons)),active_excerpts=len(active),excluded_excerpts=len(x['omitted']),details=len(x['details'])))
        for j,m in enumerate(x['details'],1):
            p=ps[m['paragraph']-1]
            assert p['text'][m['start']:m['end']]==m['evidence'] and p in active
            assert m['strength'] in ({1,2,3} if m['code'][0] in 'AB' else {0} if m['code']=='C' else {0,1,2,3,'NA'})
            details.append(dict(uid=u,detail_id=f'{u}-D{j:03}',**m,url='|'.join(t['url'] for t in p.get('links',[]) if t.get('url'))))
    assert len(reps)==len(meta) and sum(r['status']=='hold' for r in reps)==len(HOLD)
    save('classification.csv',reps)
    save('classification_details.csv',details)
    def aggregate(k,rs):
        c=Counter(r['class'] for r in rs)
        assert sum(c[g] for g in 'ABCDU')+c['']==len(rs)
        return dict(scope=k,total=len(rs),held=c[''],eligible=len(rs)-c[''],**{g:c[g] for g in 'ABCDU'},review=sum(r['status']=='review' for r in rs))
    groups=[aggregate('全国',reps)]
    for label in ['都道府県','市区町村計','政令指定市','特別区','市町村']:
        groups.append(aggregate(label,[r for r in reps if (r['unit']!='都道府県' if label=='市区町村計' else r['unit']==label)]))
    save('classification_summary.csv',groups)
    save('classification_by_prefecture.csv',[dict(pref_code=u[:2],**aggregate(name,[r for r in reps if r['uid'][:2]==u[:2] and r['uid']!=u])) for u,(name,k) in sorted(meta.items()) if k=='都道府県'])
    def cross(code,group):
        c=Counter(str(v) for v in group)
        return dict(code=code,**{'strength_'+k:c[k] for k in ('3','2','1','0','NA')},total=sum(c.values()))
    save('class_strength_summary.csv',[cross(g,[r['wording_strength'] for r in reps if r['class']==g]) for g in 'ABCDU'])
    # A uid can contribute to several distinct condition/strength cells, once per cell.
    cond={(r['uid'],r['code'],r['strength']) for r in details if r['code'][0] in 'AB'}
    cond.update((r['uid'],r['class'],r['wording_strength']) for r in reps if r['class'] in ('C','D','U'))
    save('subclass_strength_summary.csv',[cross(g,[v for _,code,v in cond if code==g]) for g in ('A1','A2','B1','B2','B3','B4','B5','C','D','U')])
    def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    names=['classification','classification_details','classification_summary','classification_by_prefecture','class_strength_summary','subclass_strength_summary']
    manifest=dict(ruleset=RULESET,code_sha256=digest(Path(__file__)),unicode_version=unicodedata.unidata_version,inputs=hashes,hold=HOLD,outputs={n+'.csv':digest(destination/(n+'.csv')) for n in names})
    (destination/'manifest.json').write_bytes((json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('directory',type=Path)
    cli.add_argument('--output',type=Path)
    args=cli.parse_args()
    if args.output:export(args.directory,args.output)
    else:
        items,hashes=inputs(args.directory)
        print('入力検査のみ',len(hashes),len(items))
