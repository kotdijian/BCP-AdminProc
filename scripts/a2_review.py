"""Print compact review windows, without publishing source caches."""
import json,re,sys
from pathlib import Path
pattern=re.compile('照会|該当|届出|届け出|手続|協議|相談|問い合わせ|問合せ|有無|確認して|確認すること|周知の|範囲|地図|分布図|公表|窓口|包蔵地内|事前調査|試掘')
def context(u):
    root=Path('.a2')/u
    meta=json.loads((root/'meta.json').read_text())
    cs=json.loads((root/'contexts').read_text())
    def score(c):
        return 3*len(pattern.findall(c[2]))+len(pattern.findall(c[3]))+int('包蔵地' in c[2])
    if not cs:return meta['status']+' 0'
    c=max(cs,key=score)
    t=c[2]
    pos=re.search('埋蔵文化|包蔵地|埋文|文化財の所在',t)
    start=max(0,pos.start()-14) if pos else 0
    return f'{len(cs)}@{c[0]} '+t[start:start+60]+' '+','.join(sorted(set(pattern.findall(c[3]))))[:26]
if __name__=='__main__':
    p=json.loads((Path('SourceMetadata/recheck_517')/sys.argv[1]/'plan.json').read_text())
    print(json.dumps({u:context(u) for u in p['queries']},ensure_ascii=False))
