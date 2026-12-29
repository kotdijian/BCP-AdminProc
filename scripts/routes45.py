"""A4/A5: plan, retry failed endpoints and trace municipal navigation."""
import sys,json,csv,re,concurrent.futures,html
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from a3_links import download,Links
g,base=sys.argv[1:3]
b=g+'-20261230-01'
B=Path('SourceMetadata/recheck_517')/b
B.mkdir(exist_ok=True)
P=B/'plan.json'
if not P.exists():
    tasks=[x for x in csv.DictReader(open('TASKS.csv')) if x['group']==g]
    assert len(tasks)==len(set(x['uid'] for x in tasks))=={'A4':10,'A5':3}[g]
    p=dict(batch_id=b,group=g,base=base,references={},domains={},queries={},previous={},retry={},tops={},names={},
           scope='前回失敗URLを重複排除し各1回。公式トップから同一ドメイン内4階層、トップ含め最大12件。web.openでも入口・再試行先と経路を補足（各経路4階層以内）。web.run 4式各5件、本文候補3件まで。取得失敗・検索断片のみ・他自治体・実績のみは採録しない。')
    for x in tasks:
        u=x['uid'];name=x['municipality'];ref=x['reference']
        assert x['status']=='pending'
        host={'01221':'www.city.nayoro.lg.jp','39428':'www.town.kuroshio.lg.jp'}.get(u,urlsplit(ref).hostname)
        p['names'][u]=name
        p['references'][u]=ref
        p['tops'][u]='https://'+host+'/'
        d=p['domains'][u]=host.removeprefix('www.')
        rows=[r for r in csv.DictReader(open('SourceMetadata/recheck_452/fetches.csv')) if r['uid']==u]
        p['previous'][u]=sorted(set(r['url'] for r in rows if r['http']=='200'))
        p['retry'][u]=list(dict.fromkeys([ref]+[r['url'] for r in rows if r['http']!='200']))
        lead={'01633':'組織一覧 課 教育委員会','21504':'"電気設備図" 入札 令和7年','47303':'組織から探す 教育委員会'}.get(u,'公式サイト サイトマップ 教育委員会')
        p['queries'][u]=[f'{name} {lead} site:{d}',f'site:{d} "埋蔵文化財" (照会 OR 届出 OR 開発 OR 相談)',f'site:{d} ("包蔵地" OR "埋蔵文化財" OR "遺跡地図")',f'"{name}" "埋蔵文化財" 事前確認 教育委員会 申請 -site:sitereports.nabunken.go.jp']
    P.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
p=json.loads(P.read_text())
assert base==p['base']
if len(sys.argv)==3:sys.exit()
def run(u):
    dest=Path('.routes')/b/u
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'log').exists():return
    log=[]
    def get(url,parent,label,depth):
        i=len(log)
        m,s=download(url,dest/str(i))
        t=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)))
        (dest/f'{i}.txt').write_text(t)
        title=re.search(r'(?is)<title[^>]*>(.*?)</title>',s)
        m.update(index=i,parent=parent,label=label,depth=depth,title=html.unescape(title[1]).strip()[:120] if title else None,matches=len(re.findall('埋蔵文化|包蔵地|埋文|遺跡地図',t)))
        log.append(m)
        return m,s
    for url in p['retry'][u]:get(url,None,'再試行',None)
    q=[(0,p['tops'][u],None,'公式トップ候補',0)]
    seen=set()
    while q and len(seen)<12:
        q.sort(key=lambda r:r[0])
        _,url,parent,label,depth=q.pop(0)
        if url in seen:continue
        seen.add(url)
        m,s=get(url,parent,label,depth)
        if depth>=4 or m['content_type']!='text/html':continue
        parser=Links();parser.feed(s)
        for link,l in parser.items:
            target=urljoin(m['redirect'] or url,link).split('#')[0]
            host=urlsplit(target).hostname or ''
            if not ('.'+host).endswith('.'+p['domains'][u]) or not target.startswith(('https://','http://')) or re.search('(?i)session|token|password|logout',target):continue
            for j,pattern in enumerate(['埋蔵|包蔵|埋文|遺跡地図|maibun','文化財|文化資産|bunkazai','サイトマップ|sitemap|トップページへ|公式ホームページへ|一般の方|町民の方|くらしの情報','生涯学習|社会教育|開発行為','教育委員会|文化・|教育・|組織から|組織一覧|教育文化|文化振興|教育課','暮らし|くらし|行政情報|町政情報|申請書|各課|行政サイト|町のホームページ|村のホームページ']):
                if re.search(pattern,l+target.split('/')[-1]):
                    q.append((j,target,m['index'],l[:100],depth+1));break
    (dest/'log').write_text(json.dumps(log,ensure_ascii=False))
with concurrent.futures.ThreadPoolExecutor(10) as pool:list(pool.map(run,p['names']))
