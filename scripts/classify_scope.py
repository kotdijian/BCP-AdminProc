"""Deterministic candidate generator. Python 3.10+, standard library only."""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path

RULESET = 'scope-1'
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
def strength(s):
    if re.search(r'不要|必要.{0,3}(?:ない|なし|ありません)|できません|しなくて|求めません|要しない',s):
        return None
    s=re.sub('必ずしも|必要事項|必要書類|必要な書類|必要な手続き|必要に応じて|必要となる場合','',s)
    if re.search(r'必ず|しなければなら|照会を要する|照会義務|(?:確認|連絡|相談|照会|問[い]?合[わ]?せ)(?:をしていただく|していただく|する|が|があることが|の|をする|を行う|いただく|することが|がどうしても)必要|要照会',s):return 3
    if re.search(r'勧め|すすめ|推奨|望まし|なるべく(?!早)|できる限り(?!早)',s):return 1
    if re.search(r'ください|下さい|願い|願います|ねがい|すること$|するように|行っていただ|いただきますよう|を要します|されたい',s):return 2
    if re.search(r'できる|できます|可能|受け付け|受付|承り|いただけます',s):return 0
    return None

def resolve_scope(s):
    """Classify the applicability of a request already accepted by v2."""
    def found(pattern):
        return re.search(pattern,s) is not None

    # An object of a yes/no question is not a geographic precondition.
    area=re.sub(r'(?:遺跡|包蔵地|区域|範囲)(?:内|の範囲内)?(?:や|及び|または|あるいは|又は|もしくは)?(?:その|遺跡|包蔵地)?(?:隣接地|周辺|付近|境界付近)?(?:に|で)?(?:該当していないか|該当するか|該当しているか|含まれるか|入っているか|あるかどうか|あるか否か|かどうか)', '',s)
    area=re.sub(r'(?:周辺|隣接地|境界付近)(?:に該当するか|であるか|かどうか)','',area)
    inside=bool(re.search(CONDITIONS['B1']+r'|(?:包蔵地|遺跡)(?:内)?(?:および|及び|や|または|又は|と)(?:それに|その|遺跡に|包蔵地)?(?:隣接|周辺|近接)|包蔵地(?:内)?に該当する(?:場合|土地)|包蔵地内において|遺跡内の場合|事業地内に包蔵地がある',area))
    nearby=bool(re.search(CONDITIONS['B2']+r'|行政指導範囲|近傍|隣り合|近隣',area))
    difficult=found(CONDITIONS['B3']+r'|判断しづら|判断.{0,5}つか|判別.{0,4}難|はっきりしない|判らない')
    # An explicit size or excavation requirement qualifies even an outside-area clause.
    threshold=found(r'面積.{0,12}[0-9]|平方メートル|m2|掘削深度|[0-9]+(?:ha|ヘクタール|坪)|大規模|一定規模|一定面積|広大な範囲|掘削を伴う|土地を掘削して|地形の変更を伴う')
    project=found(r'農地転用|太陽光|集合住宅|開発許可|宅地分譲|開発指導要綱.{0,6}該当')
    examples=found(r'(?:土木工事|開発行為|各種開発|建設工事)(?:等)?\(.+?\)|(?:太陽光|農地転用|集合住宅).{0,20}(?:など|等の)(?:の)?(?:各種|土木|工事|開発|建設)')
    special=threshold or (project and not examples)
    use=found(CONDITIONS['B5']+r'|土地鑑定|(?:書面|紙面|文書)での回答|(?:正確な|詳細な|最新の)(?:位置|情報|範囲|有無|所在).{0,28}(?:必要|希望|知りたい|確認される場合|確認する場合)|詳しいことをお知りになりたい')
    work=found(DEVELOP+r'|事業予定地|事業箇所|事業計画地|事業の計画|事業を計画|計画・立案段階|土地の改変|土地を改変|家を建')
    universal=found(CONDITIONS['A1']+r'|工事ごとに|全ての(?:土地|工事|開発|事業)|所在地に(?:関わらず|かかわらず)|場所を問わず|地区.{0,10}問わず|全域.{0,6}対象')
    # Keep coordinate requests, but do not let a transaction purpose alone imply A2.
    parallel=found(r'(?:開発|建築|建設|工事|造成).{0,18}(?:や|、|・|及び|および|又は|または|と)(?:土地の?|不動産の?)?(?:売買|取引|鑑定|不動産)|(?:不動産|売買|取引|鑑定).{0,15}(?:や|、|・|及び|および|又は|または|と)(?:土地の|土木)?(?:開発|建築|建設|工事|造成)')
    exclusive=found(r'限定|に限り|のみの場合|を目的と|目的で|のための(?:開発|工事)')
    codes=[]
    if universal and not (special or difficult or exclusive or (use and not parallel)):
        codes.append('A1')
    elif work and not (inside or nearby or difficult or special or exclusive) and (not use or parallel):
        codes.append('A2')
    if 'A1' not in codes:
        if inside:codes.append('B1')
        if nearby:codes.append('B2')
    if difficult:codes.append('B3')
    if special:codes.append('B4')
    if use:codes.append('B5')
    return codes


def sentence(s):
    """Return candidates with review reasons. Never project a filing duty onto inquiry."""
    s=unicodedata.normalize('NFKC',s).replace(' ','').strip()
    if not s:return []
    def result(code,value,reason=''):
        return [dict(code=code,strength=value if value is not None else 'NA',review=reason)]
    # Exclude downstream acts and instructions about preparing an inquiry.
    if re.search(r'照会の結果|発見した|出土した|発見された|発見の場合|工事実施中|工事中に|照会件数|照会を希望|照会したい|確認したい場合|照会を行う際|照会の際|照会する際|照会する場合|照会される場合|手続きについては|手続については',s):
        return result('D',None,'事後手続・照会方法')
    if 'ので、' in s and re.search(DEVELOP,s.rsplit('ので、',1)[1]) and re.search(CONTACT,s.rsplit('ので、',1)[1]) and re.search('届出|試掘|不要',s.split('ので、')[0]):
        s=s.rsplit('ので、',1)[1]
    if re.search('(?:手続|届出|届け出|協議|発掘調査|確認調査|試掘|不要).{0,25}ので、',s):
        tail=s.rsplit('ので、',1)[-1]
        if re.search(DEVELOP,tail) and re.search(CONTACT,tail):s=tail
    contact=re.search(CONTACT,s)
    is_map=re.search(MAP,s) and not re.search('地図.{0,12}(添付|用意|持参|記入|記載|送付|明示)|位置図|住宅地図',s)
    self_check=is_map and re.search(SELF+'|ご確認ください|ご覧ください|閲覧できます|ご参照ください|で確認して',s)
    if re.search(LATER+'|届出|届け出|第9[34]条|発掘届|発掘の届|出土|試掘調査|確認調査|事務分掌',s):
        return result('D',None,'届出・事後手続・事業記録との区別') if re.search(SCOPE,s) or contact else []
    if re.search('照会地|問い合わせ先|問合せ先',s) and not re.search(r'相談|連絡|照会(?!地)|問[い]?合[わ]?せ(?!先)',s):
        contact=None
    if not contact:
        if self_check:return result('C',0,'地図の自己確認可否')
        return result('D',None,'個別照会の対象不明') if re.search(SCOPE,s) else []
    if re.search(r'不要|必要.{0,3}(ない|なし|ありません)|できません|しなくて|要しない|求めません',s) and not re.search(CONDITIONS['B3'],s):
        return result('C',0) if self_check and re.search('照会.{0,3}不要',s) else result('D',None,'否定の対象')
    if re.search(r'回答期限|書類が必要|手数料|ご予約|電話予約|記入|持参|送付|返信|問い合わせ票|照会票|提出|添付',s):
        return result('D',None,'方法と該否照会要請を分離')
    if is_map and re.search('または|又は|あるいは|もしくは|いただくか|確認するか',s) and re.search('確認|参照|閲覧',s) and not re.search('必ず|境界|判断',s):
        return result('C',0,'地図と照会の選択関係')
    chained='照会の上、必要に応じ' in s
    if re.search('照会は申請|照会には申請|手続きが必要|提出が必要',s) and '必ず' not in s:
        return result('D',None,'他の手続への要請')
    n=2 if chained else strength(s)
    if n is None or n==0:
        return result('C',0) if self_check and n==0 else result('D',n,'対象範囲または要請が不明')
    if re.search('該当する場合|包蔵地内で|範囲内で|遺跡内で',s) and re.search('手続き|手続を|協議|調整',s) and not re.search('該当するか|有無|照会|内であるか',s):
        return result('D',None,'該当後の手続')
    codes=resolve_scope(s)
    if not codes:return result('D',n,'照会範囲不明')
    flag='複数条件・係り受け' if chained or len(codes)>1 or len(re.findall(CONTACT,s))>1 else ''
    return [dict(code=c,strength=n,review=flag) for c in codes]

def classify(uid,paragraphs):
    if uid in HOLD:
        return dict(uid=uid,group='',strength='',review=False,details=[],omitted=[],hold=HOLD[uid])
    matches=[];omitted=[]
    for i,p in enumerate(paragraphs,1):
        if p.get('kind')!='excerpt' or not p['text'].strip():continue
        status=p.get('temporal_status','unspecified')
        if status not in ('current','unspecified'):
            omitted.append([i,status]);continue
        previous=None
        for m in re.finditer(r'[^。！？\n]+',p['text']):
            segment=m.group()
            start=m.start()
            decisions=sentence(segment)
            if previous and re.search(r'確認については|確認方法は|確認の際は',segment) and re.search(CONTACT,segment) and re.search(DEVELOP,previous.group()) and re.search('該当するか|有無',previous.group()) and re.search('確認をお願い|確認してください',previous.group()):
                segment=previous.group().split('ので、')[-1]+segment
                start=previous.end()-len(previous.group().split('ので、')[-1])
                decisions=sentence(segment)
            previous=m
            for item in decisions:
                matches.append(dict(**item,paragraph=i,start=start,end=m.end(),
                    evidence=p['text'][start:m.end()],source_id=p.get('source_id'),temporal_status=status))
    codes={x['code'] for x in matches}
    groups={c[0] for c in codes}
    # General and conditional requirements remain separate in the evidence.
    conflict='A' in groups and any(x['code']=='C' and x['review']!='地図の自己確認可否' for x in matches)
    mixed_map='A' in groups and 'C' in groups
    main='D' if conflict else next((g for g in 'ABCD' if g in groups),'U')
    strengths={m['strength'] for m in matches if m['code'][0]==main}
    if main=='D' and len(strengths)>1:strengths.discard('NA')
    return dict(uid=uid,group=main,strength=next(iter(strengths)) if len(strengths)==1 and not conflict else 'NA',
                review=bool(matches) and (mixed_map or len(strengths)>1 or any(x['review'] for x in matches if x['code'][0]==main) or main in ('U','D')) or (not matches and any(p['kind']=='excerpt' and p['text'].strip() for p in paragraphs)),
                details=matches,omitted=omitted)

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
