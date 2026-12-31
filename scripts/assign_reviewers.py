"""Allocate the 100 frozen review excerpts to consenting volunteers. Python 3.11+, SciPy >=1.11."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import unicodedata
from collections import Counter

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


def participant_id(value):
    token=unicodedata.normalize('NFKC',value or '').strip().upper()
    match=re.fullmatch(r'P([0-9]{1,6})',token)
    check(match and int(match[1])>0,'協力者IDはPと正の番号で指定してください')
    return f'P{int(match[1]):02d}'


def profiles(path,population):
    persons={}
    for i,r in enumerate(csvrows(path),2):
        check(r.get('参加同意')==CONSENT,f'{i}行 同意欄を確認')
        check(all(k in r for k in FIELDS),'フォーム列名を確認')
        pid,job,years,service,gis,area,skip=[unicodedata.normalize('NFKC',r[k] or '').strip() for k in FIELDS]
        pid=participant_id(pid)
        check(pid not in persons,f'{i}行 ID範囲または重複')
        for j,t in enumerate((job,years,service,gis)):
            check(t in OPTIONS[j],f'{i}行 {FIELDS[j+1]}を確認')
        areas=split(area)
        check(areas and areas<=set(OPTIONS[4]) and (len(areas)==1 or not areas.intersection(OPTIONS[4][-2:])),f'{i}行 経験地域を確認')
        avoid={u.zfill(5) for u in split(skip)}
        check(avoid<=population,f'{i}行 除外自治体コードを確認')
        persons[pid]=(job,years,service,gis,areas,avoid)
    check(15<=len(persons)<=300,'1名1〜20件のため同意済み15〜300名が必要です')
    return {k:persons[k] for k in sorted(persons)}


def attach_roster(persons,path,population):
    # The private roster can include invited people who did not respond.
    roster={}
    for i,r in enumerate(csvrows(path),2):
        pid=participant_id(r.get('協力者ID'))
        check(pid not in roster,f'管理表{i}行 ID重複')
        roster[pid]=r
    result={}
    for pid,values in persons.items():
        check(pid in roster,f'{pid}の管理表行がありません')
        r=roster[pid]
        org=unicodedata.normalize('NFKC',r.get('機関ID') or '').strip().upper()
        group=(r.get('属性群') or '').strip().upper()
        check(org and group in ('A','B','C','D'),f'{pid}の機関ID・属性群を確認')
        extra={u.zfill(5) for u in split(r.get('除外自治体コード') or '')}
        check(extra<=population,f'{pid}の管理表除外コードを確認')
        result[pid]=(*values[:5],org,group,values[-1]|extra)
    return result


def expert(person):
    return person[6] in ('A','B')


def initial(data,persons,rng):
    """Binary assignment. Maximize cases with at least two experts, then one."""
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix
    n=len(persons)
    m=len(data)
    ids=list(persons)
    rng.shuffle(ids)
    orgs={p:persons[p][5] for p in ids}
    groups=[[p for p in ids if orgs[p]==o] for o in sorted(set(orgs.values()))]
    # Each x[i,p] is a review. Two additional indicators per case record coverage.
    x={(i,p):i*n+j for i in range(m) for j,p in enumerate(ids)}
    size=m*n+2*m
    cost=np.zeros(size)
    upper=np.ones(size)
    rows,cols,values,lo,hi=[],[],[],[],[]
    def constraint(indices,low,high,other=None):
        for k in indices:
            rows.append(len(lo)); cols.append(k); values.append(1)
        if other:
            rows.append(len(lo)); cols.append(other[0]); values.append(other[1])
        lo.append(low); hi.append(high)

    for i,r in enumerate(data):
        for p in ids:
            if r[2] in persons[p][-1]:
                upper[x[i,p]]=0
        constraint([x[i,p] for p in ids],3,3)
        for group in groups:
            if len(group)>1:
                constraint([x[i,p] for p in group],0,1)
        experts=[x[i,p] for p in ids if expert(persons[p])]
        for k in (1,2):
            indicator=m*n+2*i+k-1
            cost[indicator]=-1 if k==1 else -(m+1)
            constraint(experts,0,3,(indicator,-k))
    agree=[i for i,r in enumerate(data) if r[3].startswith('agree')]
    other=sorted(set(range(m))-set(agree))
    for subset in (range(m),agree,other):
        total=3*len(subset)
        for p in ids:
            constraint([x[i,p] for i in subset],total//n,(total+n-1)//n)
    # Tight integer upper bounds avoid symmetric searches when experts are scarce.
    ne=sum(expert(persons[p]) for p in ids)
    capacity=min(ne*((3*m+n-1)//n),3*m-(n-ne)*(3*m//n))
    constraint(range(m*n+1,size,2),0,capacity//2)
    constraint(range(m*n,size),0,capacity)
    matrix=coo_matrix((values,(rows,cols)),shape=(len(lo),size)).tocsc()
    solution=milp(cost,integrality=np.ones(size),bounds=Bounds(0,upper),
                  constraints=LinearConstraint(matrix,lo,hi),
                  options={'mip_rel_gap':0.0,'time_limit':90})
    check(solution.success,'割当の最適解を確認できません。除外・所属・人数を確認してください。'+solution.message)
    return [{p for p in ids if solution.x[x[i,p]]>0.5} for i in range(m)]


def pairs(team):
    return itertools.combinations(sorted(team),2)


def similarity(a,b):
    # Prioritize diversity of work and direct inquiry experience.
    score=sum(w for j,w in enumerate((5,1,6,1)) if a[j]==b[j] and a[j]!='回答しない')
    return score+int(bool((a[4]&b[4])-{'該当なし','回答しない'}))


def optimize(data,persons,teams,rng,steps):
    lengths=[len(r[1]) for r in data]
    mean=3*sum(lengths)/len(persons)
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
        if any(len({persons[u][5] for u in team})!=3 for team in (c,d)):
            continue
        # Preserve the optimized coverage, including coverage by a single expert.
        if sorted(sum(expert(persons[u]) for u in z) for z in (a,b)) != sorted(
                sum(expert(persons[u]) for u in z) for z in (c,d)):
            continue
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
    n=len(persons)
    check(len(teams)==100 and 15<=n<=300,'人数または対象数不一致')
    for r,t in zip(data,teams,strict=True):
        check(len(t)==3 and all(r[2] not in persons[p][-1] for p in t),'重複・除外違反')
        check(len({persons[p][5] for p in t})==3,'同一機関重複')
    sizes=[]
    coverage=Counter(sum(expert(persons[p]) for p in t) for t in teams)
    counts=Counter()
    for p in persons:
        work=[r for r,t in zip(data,teams) if p in t]
        a=sum(x[3].startswith('agree') for x in work)
        counts[len(work)]+=1
        for amount,total in [(len(work),300),(a,90),(len(work)-a,210)]:
            check(total//n<=amount<=(total+n-1)//n,'配分不一致')
        sizes.append(sum(len(x[1]) for x in work))
    cnt=Counter(k for t in teams for k in pairs(t))
    return dict(reviews=sum(map(len,teams)),min_chars=min(sizes),max_chars=max(sizes),
                participants=n,workload=dict(counts),expert_counts=dict(coverage),
                cases_below_two_experts=coverage[0]+coverage[1],mean_chars=sum(sizes)/n,distinct_pairs=len(cnt),max_shared=max(cnt.values()),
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


def run(folder,responses,out,seed=20261231,steps=60000,*,roster,xlsx=False):
    if xlsx:
        import openpyxl  # Check dependency before creating private outputs.
    check(not out.resolve().is_relative_to(ROOT),'出力先はリポジトリ外を指定してください')
    data,population=records(folder)
    persons=attach_roster(profiles(responses,population),roster,population)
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
    save(out/'private_coverage.csv',[['id','experts','direct_experience'],
          *[(x[0],sum(expert(persons[p]) for p in t),
             sum(persons[p][2] in ('主担当','補助・兼務') for p in t))
            for x,t in zip(data,teams)]])
    import scipy
    stats=dict(seed=seed,steps=steps,scipy=scipy.__version__,before=before,after=after)
    (out/'audit.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('sample',type=Path)
    cli.add_argument('responses',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--roster',type=Path,required=True,help='非公開CSV（協力者ID,機関ID,属性群,除外自治体コード）')
    cli.add_argument('--seed',type=int,default=20261231)
    cli.add_argument('--xlsx',action='store_true',help='CSVに加えて選択式の個人票を作成（openpyxl が必要）')
    args=cli.parse_args()
    print(run(args.sample,args.responses,args.output,args.seed,roster=args.roster,xlsx=args.xlsx))
