"""Allocate the 100 frozen review excerpts to 15 volunteers. Standard library, Python 3.11+."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import unicodedata
from collections import Counter, deque

BLIND_HASH = '02ad21066e6b6ccf4980ee2b1cf23675f576c0bc721e6788f6ebf7c1298cde64'
FIELDS = ['協力者ID','行政勤務経験','行政経験年数','該否照会対応','遺跡地図・GIS','経験地域','除外自治体コード']
OPTIONS = [
    ['都道府県','市区町村','両方','なし','回答しない'],
    ['なし','5年未満','5年以上10年未満','10年以上20年未満','20年以上','回答しない'],
    ['主担当','補助・兼務','なし','回答しない'],
    ['あり','なし','回答しない'],
    ['北海道','東北','関東','中部','近畿','中国','四国','九州・沖縄','該当なし','回答しない']]
CONSENT='説明を読み、協力に同意します'
ROOT=Path(__file__).resolve().parents[1]
KEY='BCP-LLM-20261231-01'
HEADER=["判定ID","原文抜粋（この抜粋だけで回答。空行の前後も同じ自治体です。包蔵地と分かった後の届出・協議は除きます。）","Q1 予定地が包蔵地に当たるか、自治体に照会するよう書かれていますか？ 特定の場合だけ求める記述も「はい」です。","Q2 工事や開発全般に照会を求めていますか？ 別の文で特定の場合にも求めていればQ3にも回答します。","Q2a 工事や開発全般について、どんな言葉で問い合わせを求めていますか？ 全般への呼びかけがなければ空欄で次へ。","Q3 照会を求める条件は何ですか？「隣接地の場合」はB2。「隣接地かを確認」だけならB2に含めません。","Q3a Q3で選んだ条件のとき、どんな言葉で問い合わせを求めていますか？ 条件がなければ空欄で次へ。","Q3 追加条件があれば残りの番号を入力（例 B2 B4）。B1 包蔵地内／B2 周辺・指定地域／B3 判断困難／B4 工事内容／B5 利用目的","Q4 公開地図などで自分で確認すれば、照会は不要と書かれていますか？ 公開地図のあるなしの判定ではありません。","判断の根拠・迷った点（任意）。強さが異なる場合は、条件と表現の組み合わせを記入してください。"]


def csvrows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerows(rows)


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def records(folder):
    blind=json.loads((folder/'blind.json').read_text(encoding='utf-8'))
    keys=csvrows(folder/'key.csv')
    check(len(keys)==len(blind)==100,'100件の固定標本が必要です')
    # Validate IDs and strata against the original draw, never attach labels to a packet.
    rows=csvrows(ROOT/'Analysis/llm_comparison/comparison.csv')
    population={r['uid'] for r in rows}
    quota=csvrows(ROOT/'Analysis/llm_comparison/sampling.csv')
    selected={}
    for q in quota:
        k=q['stratum']
        pool=[r['uid'] for r in rows if (('agree_'+r['py_class']) if r['comparison']=='agree' else r['comparison'])==k]
        for u in sorted(pool,key=lambda u:sha(KEY+'/draw/'+u))[:int(q['n'])]:
            selected[u]=k
    order=sorted(selected,key=lambda u:sha(KEY+'/order/'+u))
    data=[]
    for i,(x,k,u) in enumerate(zip(blind,keys,order,strict=True),1):
        check(x['id']==k['id']==f'R{i:03}' and u==k['uid'] and selected[u]==k['stratum'],'標本キー不一致')
        check(x['text'].strip(), '原文の空欄')
        data.append((x['id'],x['text'],u,selected[u]))
    check(sha(json.dumps(blind,ensure_ascii=False))==BLIND_HASH,'固定原文と不一致')
    return data,population


def split(s):
    return set(filter(None,re.split(r'[,、;\s]+',s)))


def profiles(path,population):
    persons={}
    for i,r in enumerate(csvrows(path),2):
        check(r.get('参加同意')==CONSENT,f'{i}行 同意欄を確認')
        check(all(k in r for k in FIELDS),'フォーム列名を確認')
        pid,job,years,service,gis,area,skip=[unicodedata.normalize('NFKC',r[k] or '').strip() for k in FIELDS]
        check(re.fullmatch(r'P(?:0[1-9]|1[0-5])',pid) and pid not in persons,f'{i}行 ID範囲または重複')
        for j,t in enumerate((job,years,service,gis)):
            check(t in OPTIONS[j],f'{i}行 {FIELDS[j+1]}を確認')
        areas=split(area)
        check(areas and areas<=set(OPTIONS[4]) and (len(areas)==1 or not areas.intersection(OPTIONS[4][-2:])),f'{i}行 経験地域を確認')
        avoid={u.zfill(5) for u in split(skip)}
        check(avoid<=population,f'{i}行 除外自治体コードを確認')
        persons[pid]=(job,years,service,gis,areas,avoid)
    check(len(persons)==15,'同意済みの異なる15名が必要です')
    return {k:persons[k] for k in sorted(persons)}


def initial(data,persons,rng):
    # Integral max flow. A case-person edge has capacity one.
    teams=[set() for _ in data]
    for same,limit in [(True,6),(False,14)]:
        graph={}
        def edge(a,b,n):
            graph.setdefault(a,{})[b]=n
            graph.setdefault(b,{})[a]=0
        indices=[i for i,r in enumerate(data) if r[3].startswith('agree')==same]
        rng.shuffle(indices)
        for i in indices:
            edge('source',i,3)
            for p in rng.sample(list(persons),15):
                if data[i][2] not in persons[p][-1]:
                    edge(i,p,1)
        for p in persons:
            edge(p,'sink',limit)
        for _ in range(3*len(indices)):
            prev={'source':None}
            queue=deque(['source'])
            while queue and 'sink' not in prev:
                u=queue.popleft()
                for v,cap in graph[u].items():
                    if cap and v not in prev:
                        prev[v]=u
                        queue.append(v)
            check('sink' in prev,'申告除外を守る割り当てが不可能です。担当者の構成を確認してください')
            v='sink'
            while prev[v] is not None:
                u=prev[v]
                graph[u][v]-=1
                graph[v][u]+=1
                v=u
        for i in indices:
            teams[i]={p for p in persons if graph[i].get(p)==0}
    return teams


def pairs(team):
    return itertools.combinations(sorted(team),2)


def similarity(a,b):
    # Prioritize diversity of work and direct inquiry experience.
    score=sum(w for j,w in enumerate((5,1,6,1)) if a[j]==b[j] and a[j]!='回答しない')
    return score+int(bool((a[4]&b[4])-{'該当なし','回答しない'}))


def optimize(data,persons,teams,rng,steps):
    lengths=[len(r[1]) for r in data]
    mean=sum(lengths)/5
    counts=Counter(pair for t in teams for pair in pairs(t))
    loads=Counter()
    strata=Counter()
    for i,t in enumerate(teams):
        for p in t:
            loads[p]+=lengths[i]
            strata[p,data[i][3]]+=1
    sim={(p,q):similarity(persons[p],persons[q]) for p,q in pairs(persons)}
    def paircost(k,n):
        return sim[k]*n+2*n*n
    def cost(p):
        return ((loads[p]-mean)/(0.04*mean))**2
    same=[[j for j,r in enumerate(data) if r[3].startswith('agree')==x[3].startswith('agree')] for x in data]
    for _ in range(steps):
        i=rng.randrange(len(data))
        j=rng.choice(same[i])
        a,b=teams[i],teams[j]
        if a==b:
            continue
        p,q=rng.choice(sorted(a-b)),rng.choice(sorted(b-a))
        if data[j][2] in persons[p][-1] or data[i][2] in persons[q][-1]:
            continue
        c,d=a-{p}|{q},b-{q}|{p}
        delta=Counter(pairs(c))+Counter(pairs(d))
        delta.subtract(pairs(a))
        delta.subtract(pairs(b))
        diff=sum(paircost(k,counts[k]+n)-paircost(k,counts[k]) for k,n in delta.items() if n)
        s,t=data[i][3],data[j][3]
        if s!=t:
            diff+=2*(strata[p,t]-strata[p,s]+strata[q,s]-strata[q,t]+2)
        change=lengths[j]-lengths[i]
        diff-=cost(p)+cost(q)
        loads[p]+=change
        loads[q]-=change
        diff+=cost(p)+cost(q)
        if diff < -1e-8:
            teams[i],teams[j]=c,d
            counts.update(delta)
            strata[p,s]-=1
            strata[q,t]-=1
            strata[q,s]+=1
            strata[p,t]+=1
        else:
            loads[p]-=change
            loads[q]+=change


def audit(data,persons,teams):
    check(len(teams)==100 and len(persons)==15,'人数または対象数不一致')
    for r,t in zip(data,teams,strict=True):
        check(len(t)==3 and all(r[2] not in persons[p][-1] for p in t),'重複・除外違反')
    sizes=[]
    for p in persons:
        work=[r for r,t in zip(data,teams) if p in t]
        check(len(work)==20 and sum(x[3].startswith('agree') for x in work)==6,'配分不一致')
        sizes.append(sum(len(x[1]) for x in work))
    cnt=Counter(k for t in teams for k in pairs(t))
    return dict(reviews=sum(map(len,teams)),min_chars=min(sizes),max_chars=max(sizes),
                mean_chars=sum(sizes)/15,distinct_pairs=len(cnt),max_shared=max(cnt.values()),
                differing_jobs=sum(len({persons[p][0] for p in t}-{'回答しない'})>=2 for t in teams),
                differing_roles=sum(len({persons[p][2] for p in t}-{'回答しない'})>=2 for t in teams))


def answer_book(rows):
    """Optional single-tab answer sheet. Install openpyxl and run with --xlsx."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter
    if __package__:
        from .review_llm import ANSWERS
    else:
        from review_llm import ANSWERS
    book = Workbook()
    ws = book.active
    ws.title = '独立判定'
    ws.freeze_panes = 'C2'
    ws.append(HEADER)
    for row in rows:
        ws.append(row)
        ws.cell(ws.max_row, 2).data_type = 's'
    for i,width in enumerate([14,50,34,30,31,30,31,25,30,26]):
        col = get_column_letter(i+1)
        ws.column_dimensions[col].width = width
        if i in ANSWERS:
            choices = ','.join(ANSWERS[i])
            if len(choices)>253 or any(',' in s or '"' in s for s in ANSWERS[i]):
                raise ValueError('選択肢がリスト形式の制限を超えています')
            rule = DataValidation(type='list',formula1='"'+choices+'"',
                                  allow_blank=True,showErrorMessage=True)
            rule.error = '一覧から選択してください'
            ws.add_data_validation(rule)
            rule.add(f'{col}2:{col}{ws.max_row}')
    ws.row_dimensions[1].height = 140
    for row in ws:
        head = row[0].row == 1
        for cell in row:
            cell.alignment = Alignment(wrap_text=True,vertical='center' if head else 'top')
            if head:
                cell.font = Font(color='FFFFFF',bold=True)
                cell.fill = PatternFill('solid',fgColor='13575D')
            elif cell.column >= 3:
                cell.fill = PatternFill('solid',fgColor='EFF8F6' if cell.row%2 else 'F8FBFB')
    return book


def run(folder,responses,out,seed=20261231,steps=60000,*,xlsx=False):
    if xlsx:
        import openpyxl  # Check dependency before creating private outputs.
    check(not out.resolve().is_relative_to(ROOT),'出力先はリポジトリ外を指定してください')
    data,population=records(folder)
    persons=profiles(responses,population)
    rng=random.Random(seed)
    teams=initial(data,persons,rng)
    before=audit(data,persons,teams)
    optimize(data,persons,teams,rng,steps)
    after=audit(data,persons,teams)
    out.mkdir(parents=True,exist_ok=False,mode=0o700)
    dest=out/'individual'
    dest.mkdir(mode=0o700)
    for p in persons:
        rows=[(x[0],x[1],*['']*8) for x,t in zip(data,teams) if p in t]
        rng.shuffle(rows)
        save(dest/(p+'.csv'),[HEADER,*rows])
        if xlsx:
            answer_book(rows).save(dest/(p+'.xlsx'))
    save(out/'private_key.csv',[['id','uid','stratum','p1','p2','p3'],
          *[(x[0],x[2],x[3],*sorted(t)) for x,t in zip(data,teams)]])
    stats=dict(seed=seed,steps=steps,before=before,after=after)
    (out/'audit.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('sample',type=Path)
    cli.add_argument('responses',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--seed',type=int,default=20261231)
    cli.add_argument('--xlsx',action='store_true',help='CSVに加えて選択式の個人票を作成（openpyxl が必要）')
    args=cli.parse_args()
    print(run(args.sample,args.responses,args.output,args.seed,xlsx=args.xlsx))
