"""Deterministic candidate generator. Python 3.10+, standard library only."""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path

RULESET = 'candidate-1'
CONDITIONS = {
 'A1':r'内外を問わず|内外にかかわらず|区域外でも|範囲外でも|包蔵地外でも|すべての(?:工事|開発|土地)|全件',
 'B1':r'(?:包蔵地|遺跡|区域|範囲)内(?:の|で|に|と|の場合)',
 'B2':r'近接|境界|隣接|周辺|付近|[0-9]+(?:m|メートル)以内|指定地域',
 'B3':r'判断.{0,7}(?:難|迷|できな|困難)|不明な場合|わからない|分からない|判別.{0,4}難',
 'B4':r'面積|平方メートル|m2|掘削深|開発許可|太陽光|集合住宅|([0-9]+)(?:ha|ヘクタール)',
 'B5':r'不動産|取引|売買|正式.{0,4}回答|証明書|重要事項説明',
}
DEVELOP=r'工事|開発|建築|建設|造成|建替|建て替|事業計画'
CONTACT=r'照会|問[い]?合[わ]?せ|お尋ね|相談|(?:窓口|電話|担当課|委員会|課).{0,12}確認|連絡'
LATER=r'届出|届け出|通知書|発掘調査|保存協議|添付書類|提出|発見した'
MAP=r'地図|マップ|GIS|ウェブ|ホームページ'
SELF=r'自己判断|ご自身|自ら確認|各自|自己確認|確認できます|確認することができます'
SCOPE=r'埋蔵文化財|遺跡|包蔵地|該当|該否|所在|有無'
def strength(s):
    if re.search(r'不要|必要.{0,3}(?:ない|なし|ありません)|できません|しなくて|求めません|要しない',s):
        return None
    if re.search(r'必ず|必要|しなければなら|義務',s):return 3
    if re.search(r'勧め|すすめ|推奨|望まし|なるべく|できる限り',s):return 1
    if re.search(r'ください|下さい|願い|すること$|されたい',s):return 2
    if re.search(r'できる|できます|可能|受け付け|受付|承り|いただけます',s):return 0
    return None

def sentence(s):
    """Return candidates with review reasons. Never project a filing duty onto inquiry."""
    s=unicodedata.normalize('NFKC',s).replace(' ','').strip()
    if not s:return []
    def result(code,value,reason=''):
        return [dict(code=code,strength=value if value is not None else 'NA',review=reason)]
    contact=re.search(CONTACT,s)
    self_check=re.search(MAP,s) and re.search(SELF,s)
    if re.search(LATER,s) or re.search(r'工事中|調査実績|件数|事務分掌',s):
        return result('D',None,'届出・事後手続・事業記録との区別') if re.search(SCOPE,s) or contact else []
    if not contact:
        if self_check:return result('C',0,'自己確認で完結するか確認')
        return result('D',None,'個別照会の対象不明') if re.search(SCOPE,s) else []
    if re.search(r'不要|必要.{0,3}(ない|なし|ありません)|できません|しなくて|要しない|求めません',s):
        return result('C',0) if self_check and re.search('照会.{0,3}不要',s) else result('D',None,'否定の対象')
    if re.search(MAP,s) and re.search('または|又は|あるいは|もしくは|いただくか|確認するか',s):
        return result('C',0,'地図と照会の選択関係')
    if re.search(r'回答期限|手数料|ご予約|電話予約|記入|持参|送付|返信',s):
        return result('D',None,'方法と該否照会要請を分離')
    n=strength(s)
    if n is None or n==0:
        return result('C',0) if self_check and n==0 else result('D',n,'対象範囲または要請が不明')
    codes=[key for key,rx in CONDITIONS.items() if re.search(rx,s)]
    if not codes and re.search(DEVELOP,s):codes=['A2']
    if not codes:return result('D',n,'照会範囲不明')
    flag='複数条件・係り受け' if len(codes)>1 or len(re.findall(CONTACT,s))>1 else ''
    return [dict(code=c,strength=n,review=flag) for c in codes]

def classify(uid,paragraphs):
    matches=[];omitted=[]
    for i,p in enumerate(paragraphs,1):
        if p.get('kind')!='excerpt' or not p['text'].strip():continue
        status=p.get('temporal_status','unspecified')
        if status not in ('current','unspecified'):
            omitted.append([i,status]);continue
        for m in re.finditer(r'[^。！？\n]+',p['text']):
            for item in sentence(m.group()):
                matches.append(dict(**item,paragraph=i,start=m.start(),end=m.end(),
                    evidence=m.group(),source_id=p.get('source_id'),temporal_status=status))
    codes={x['code'] for x in matches}
    groups={c[0] for c in codes}
    # General and conditional requirements remain separate in the evidence.
    conflict='A' in groups and 'C' in groups
    main='D' if conflict else next((g for g in 'ABCD' if g in groups),'U')
    strengths={m['strength'] for m in matches if m['code'][0]==main}
    return dict(uid=uid,group=main,strength=next(iter(strengths)) if len(strengths)==1 and not conflict else 'NA',
                review=conflict or len(strengths)>1 or any(x['review'] for x in matches) or main in ('U','D'),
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

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('directory',type=Path)
    cli.add_argument('--output',type=Path)
    args=cli.parse_args()
    items,hashes=inputs(args.directory)
    if not args.output:
        print('入力検査のみ',len(hashes),len(items));return
    output=dict(ruleset=RULESET,code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                unicode_version=unicodedata.unidata_version,inputs=hashes,
                candidates=[classify(u,items[u]) for u in sorted(items)])
    args.output.write_text(json.dumps(output,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
