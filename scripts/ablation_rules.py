"""Five independently switchable rule groups for the frozen v2 -> v3.1 contrast.
Only the three scored outputs are returned. No UID or gold label enters sentence().
"""
import re
import unicodedata
import classify_text as v2
import classify_v31 as v31
from classify_text import CONTACT, DEVELOP, LATER, MAP, SCOPE, SELF
from classify_v31 import ASK, CHANNEL, FILING, MAP_RX, OFFICE, POST, PURPOSE, force, has


def sentence(s,prev,mask):
    purpose,context,scope,modal,maps = [bool(mask & (1<<i)) for i in range(5)]
    CONDITIONS = v31.CONDITIONS if scope else v2.CONDITIONS
    WORK = v31.WORK if scope else DEVELOP
    if not context:
        prev = ''

    def emit(code,n='NA',reason=''):
        return [dict(code=code,strength=n,review=reason)]
    def uncertain(reason,n='NA'):
        return emit('D',n,reason)
    if not s:
        return []
    explicit=has(PURPOSE,s)
    def result(code,value,reason=''):
        return [dict(code=code,strength=value if value is not None else 'NA',review=reason)]
    if purpose:
        if has('文化財.{0,8}に関すること|主な業務内容|留意点については',s) and not has(r'包蔵地|埋蔵文化財|遺跡|照会',s):
            return []
        if has('周辺.{0,10}地図|地図.{0,8}周辺',s) and has('添付|地番|明記|示し',s):
            return uncertain('添付図面の記載')
        if has('受付フォーム|申請フォーム',s) and not has('計画|工事|開発|必要|該当|照会してください',s):
            return uncertain('フォームの案内')
        if has('照会|問[い]?合[わ]?せ',s) and has('対応しています|対応しております|受け付けています',s) and not has('ください|必ず',s):
            return uncertain('行政への照会受付',0)
    if maps:
        if has('地図|マップ|GIS',s) and has('ご確認いただくか|確認するか|閲覧することができます|を確認するか',s) and has(ASK,s) and not has('必ず|難しい|不明',s):
            return emit('C',0,'地図と個別照会の選択')
        if has('地図|分布図',s) and has('閲覧し.{0,3}確認|冊子|パンフレット',s) and has('確認',s) and not has('必ず|目安|参考',s):
            return emit('C',0,'配布・備付資料の自己閲覧')
    if has('有無|該当|範囲',prev) and has('不明確|文書による回答',s) and has('文書を提出',s):
        keys=[k for k in ('B3','B5') if has(CONDITIONS[k],s)]
        if keys:return [dict(code=k,strength=2,review='書面による所在照会') for k in keys]
    if purpose:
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
    else:
        # Exclude downstream acts and instructions about preparing an inquiry.
        if re.search(r'照会の結果|発見した|出土した|発見された|発見の場合|工事実施中|工事中に|照会件数|照会を希望|照会したい|確認したい場合|照会を行う際|照会の際|照会する際|照会する場合|照会される場合|手続きについては|手続については',s):
            return result('D',None,'事後手続・照会方法')
        if 'ので、' in s and re.search(DEVELOP,s.rsplit('ので、',1)[1]) and re.search(CONTACT,s.rsplit('ので、',1)[1]) and re.search('届出|試掘|不要',s.split('ので、')[0]):
            s=s.rsplit('ので、',1)[1]
        if re.search('(?:手続|届出|届け出|協議|発掘調査|確認調査|試掘|不要).{0,25}ので、',s):
            tail=s.rsplit('ので、',1)[-1]
            if re.search(DEVELOP,tail) and re.search(CONTACT,tail):s=tail
        contact=re.search(CONTACT,s)
        if re.search(LATER+'|届出|届け出|第9[34]条|発掘届|発掘の届|出土|試掘調査|確認調査|事務分掌',s):
            return result('D',None,'届出・事後手続・事業記録との区別') if re.search(SCOPE,s) or contact else []
        if re.search('照会地|問い合わせ先|問合せ先',s) and not re.search(r'相談|連絡|照会(?!地)|問[い]?合[わ]?せ(?!先)',s):
            contact=None
        direct = bool(contact)
    if modal:
        if has('確認する場合|確認される場合',s) and has('正確な|詳細な',s):
            s=re.sub(r'(正確な|詳細な)(範囲|確認|情報).{0,16}必要',r'\1\2',s)
    if purpose:
        direct=has(ASK,s) or consult or request_form or (has(OFFICE,s) and has(r'確認|お伝え|お持ち',s))
        if has('位置図|送信|添付|持参|メール',s) and has('問い合わせ受付表|照会依頼',s) and not has('照会してください',s):
            return uncertain('受付方法')
        if has(FILING,s) and not (consult or request_form or has(r'有無の確認について.{0,20}届け出',s)):
            return uncertain('届出・発掘等の手続')
        if has(r'該当する場合|範囲内で|遺跡内で|包蔵地内で',s) and has(r'取扱|手続|協議|調整',s) and not explicit:
            return uncertain('該当後手続')
        if not has('(?:照会|問[い]?合[わ]?せ)(?:して|をお願い|ください)',s) and has(r'照会を希望|照会の際|照会する際|記入|添付|持参|返信|手数料|必要事項|位置図|送付|予約|書類を|照会用紙',s) and not request_form:
            return uncertain('照会方法と対象の分離',2 if has(r'(?:照会|問[い]?合[わ]?せ)してください',s) else 'NA')
    conditions=[k for k,v in CONDITIONS.items() if has(v,s)]
    if maps:
        map_ref=has(MAP_RX,s) or (has(MAP_RX,prev) and has(r'同図|この地図|同サイト|赤い網掛け|該当していなければ',s))
        self_check=map_ref and has(r'確認でき|確認することができ|確認いただ|お調べ|参照ください|確認して|確認ください|検索をして|検索でき|判断できる|ご覧ください|閲覧でき|手続きは不要|網掛け',s)
        choice=has(r'いただくか|または|又は|もしくは|確認するか|希望の方',s)
        if self_check and not conditions and (not direct or choice) and not has('あくまで|目安|概略|参考|必ず.{0,14}問い合わせ',s):
            return emit('C',0,'自己確認の完結性')
    else:
        is_map=re.search(MAP,s) and not re.search('地図.{0,12}(添付|用意|持参|記入|記載|送付|明示)|位置図|住宅地図',s)
        self_check=is_map and re.search(SELF+'|ご確認ください|ご覧ください|閲覧できます|ご参照ください|で確認して',s)
        if not direct and self_check:
            return result('C',0,'地図の自己確認可否')
    if purpose:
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
    else:
        if not contact:
            return result('D',None,'個別照会の対象不明') if re.search(SCOPE,s) else []
        if re.search(r'不要|必要.{0,3}(ない|なし|ありません)|できません|しなくて|要しない|求めません',s) and not re.search(CONDITIONS['B3'],s):
            return result('C',0) if self_check and re.search('照会.{0,3}不要',s) else result('D',None,'否定の対象')
        if re.search(r'回答期限|書類が必要|手数料|ご予約|電話予約|記入|持参|送付|返信|問い合わせ票|照会票|提出|添付',s):
            return result('D',None,'方法と該否照会要請を分離')
    if not maps:
        if is_map and re.search('または|又は|あるいは|もしくは|いただくか|確認するか',s) and re.search('確認|参照|閲覧',s) and not re.search('必ず|境界|判断',s):
            return result('C',0,'地図と照会の選択関係')
    if not purpose:
        if re.search('照会は申請|照会には申請|手続きが必要|提出が必要',s) and '必ず' not in s:
            return result('D',None,'他の手続への要請')
    # A leading predicate in the preceding sentence may govern the next request.
    ctx=bool(prev and has(PURPOSE+'|確認|判断|開発を|工事を',prev)
             and not has(POST+'|'+FILING,prev) and not has(ASK,prev) and not has('受付|事務|事業実績',prev)
             and not has(WORK,s) and not conditions and not has(CHANNEL,s))
    subject=prev+s if ctx else s
    if purpose:
        if has('照会できる|照会可能|受け付け|担当窓口|問合せも可能',s) and not has('ください|必要|必ず',s):
            return uncertain('照会手段の情報',0)
    if ctx:
        conditions=[k for k,v in CONDITIONS.items() if has(v,subject)]
    if modal:
        n=force(s)
        if has('詳細|正確',s) and has('必要な場合|必要な際',s) and has('ください|下さい',s) and '必ず' not in s:
            n=2
    else:
        n=v2.strength(s)
        if n is None:
            n='NA'
    if '照会の上、必要に応じ' in s:
        n=2
    if purpose:
        if has('該当している場合|該当した場合',s) and has('相談',s) and not explicit:
            return uncertain('該当後の相談')
        if has(CHANNEL,s) and not conditions:
            return uncertain('照会する場合の受付方法',n)
    if n in ('NA',0):
        if not maps and self_check and n==0:
            return emit('C',0)
        return uncertain('対象又は要請が不明',n)
    if purpose:
        if has(r'地図.{0,8}用意|書類が必要|回答期限|送信|照会の場合|照会にあたって',s):
            return uncertain('手段の指定')
    else:
        if re.search('該当する場合|包蔵地内で|範囲内で|遺跡内で',s) and re.search('手続き|手続を|協議|調整',s) and not re.search('該当するか|有無|照会|内であるか',s):
            return result('D',None,'該当後の手続')
    if scope:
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
    else:
        if 'A1' in conditions and 'B1' in conditions:conditions.remove('B1')
        if 'A1' in conditions and 'B4' in conditions:conditions.remove('A1')
        if 'B5' in conditions and re.search('開発|土木工事',subject) and re.search('や|など|、',subject) and not re.search('目的|資料とする',subject):
            conditions.append('A2')
        if not conditions and re.search(DEVELOP,subject):conditions=['A2']
    if not conditions:
        return uncertain('対象の限定不明',n)
    note='直前文を参照' if ctx else '複数条件' if len(conditions)>1 else ''
    return [dict(code=c,strength=n,review=note) for c in conditions]


def predict(uid,paragraphs,mask):
    if not 0 <= mask < 32:
        raise ValueError(mask)
    if uid in v2.HOLD:
        return ('','','')
    matches=[]
    prev=''
    source=None
    for p in paragraphs:
        if p['kind']!='excerpt':
            if p['kind'] in ('source_title','subheading','note'):
                prev=''
            continue
        if not p['text'].strip():
            continue
        if p.get('temporal_status','unspecified') not in ('current','unspecified'):
            prev=''
            continue
        sid=p.get('source_id') or tuple(t.get('url') for t in p.get('links',[]))
        if source!=sid:
            prev=''
        source=sid
        previous=None
        for m in re.finditer(r'[^。！？\n]+',p['text']):
            segment=m.group()
            if mask & 2:
                segment=re.sub(r'\s+','',unicodedata.normalize('NFKC',segment))
                if not segment:
                    continue
                if has(r'〔略〕|〔前略〕',segment):
                    prev=''
            else:
                if previous and re.search(r'確認については|確認方法は|確認の際は',segment) and re.search(CONTACT,segment) and re.search(DEVELOP,previous.group()) and re.search('該当するか|有無',previous.group()) and re.search('確認をお願い|確認してください',previous.group()):
                    segment=previous.group().split('ので、')[-1]+segment
                previous=m
                segment=unicodedata.normalize('NFKC',segment).replace(' ','').strip()
            for item in sentence(segment,prev,mask):
                item['approx']=has('おおまか|参考.{0,5}程度|概略|目安',m.group())
                matches.append(item)
            prev=segment
    groups={x['code'][0] for x in matches}
    main=next((g for g in 'ABCD' if g in groups),'U')
    if mask & 16:
        if main=='C' and any(x['code']=='C' and x['approx'] for x in matches):
            for d in matches:
                if d['code']=='C':
                    d.update(code='D',strength='NA')
            main='D'
    elif 'A' in groups and any(x['code']=='C' and x['review']!='地図の自己確認可否' for x in matches):
        return ('D','','NA')
    strengths={m['strength'] for m in matches if m['code'][0]==main}
    if main=='D' and len(strengths)>1:
        strengths.discard('NA')
    sub='|'.join(sorted({m['code'] for m in matches if main in 'AB' and m['code'][0]==main}))
    return main,sub,str(next(iter(strengths)) if len(strengths)==1 else 'NA')
