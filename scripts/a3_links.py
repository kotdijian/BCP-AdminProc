"""Inspect candidate links on the registered page. Do not publish .a3/."""
import sys,re,json,subprocess as sp,hashlib,concurrent.futures
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from datetime import datetime,timezone,timedelta
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items=[]
        self.link=None
    def handle_starttag(self,t,a):
        if t=='a':
            self.link=dict(a).get('href')
            self.label=''
        if t=='img' and self.link:self.label+=dict(a).get('alt') or ''
    def handle_data(self,s):
        if self.link:self.label+=s.strip()
    def handle_endtag(self,t):
        if t=='a' and self.link:
            self.items.append((self.link,self.label))
            self.link=None
def download(url,path):
    m=dict(url=url,time=datetime.now(timezone(timedelta(hours=9))).isoformat(timespec='seconds'),method='curl',status='error',http=None,redirect=None,sha256=None,content_type=None,ocr_pages=[])
    r=sp.run(['curl','-sSL','--max-time','13','--max-filesize','40000000','-o',str(path),'-w','%{http_code} %{url_effective}',url],capture_output=True)
    m['curl_code']=r.returncode
    if not r.stdout:return m,''
    code,final=r.stdout.decode().split(' ',1)
    m.update(http=int(code) or None,redirect=final.split('?')[0])
    if r.returncode or code!='200':return m,''
    data=path.read_bytes()
    m['sha256']=hashlib.sha256(data).hexdigest()
    if b'%PDF-' in data[:1024]:
        m.update(content_type='application/pdf',method='curl + pdftotext -layout')
        s=sp.run(['pdftotext','-layout',str(path),'-'],capture_output=True).stdout.decode(errors='replace')
    elif b'html' in data[:4000].lower():
        m.update(content_type='text/html')
        for enc in ['utf8','cp932','euc_jp']:
            try:s=data.decode(enc);break
            except UnicodeError:s=data.decode(errors='replace')
    else:return m,''
    if s.strip():m['status']='ok'
    return m,s
def run(u):
    dest=Path('.a3')/u
    dest.mkdir(exist_ok=True,parents=True)
    if (dest/'log').exists():return
    url=p['references'][u]
    root,s=download(url,dest/'source')
    links=Links()
    links.feed(s)
    found={}
    for href,label in links.items:
        target=urljoin(root.get('redirect') or url,href).split('#')[0]
        host=urlsplit(target).hostname or ''
        if not target.startswith(('https://','http://')) or target==url or target in found:continue
        if host!=urlsplit(url).hostname and not ('.'+host).endswith('.'+p['domains'][u]):continue
        if re.search(r'(?i)session|token|password|logout',target):continue
        x=label+target.split('/')[-1]
        score=3 if re.search('埋蔵|包蔵|埋文|発掘届|遺跡地図|maibun|文化財.*(照会|確認|申請|様式)',x) else 2 if re.search('開発指導|開発行為|事前協議|建築確認|文化財保護|土地利用|文化財の保護|bunkazai',x) else 1 if re.search('文化財|遺跡|社会教育|生涯学習',x) else 0
        if score:found[target]=dict(url=target,label=label[:110],priority=score,old=target in p['previous'][u])
    candidates=sorted(found.values(),key=lambda h:(h['old'],-h['priority']))
    for i,h in enumerate(candidates):
        if i>=2 or h['old']:
            h['reason']='前回取得済み' if h['old'] else '候補上限外'
            continue
        m,t=download(h['url'],dest/str(i))
        text=re.sub(r'<[^>]+>',' ',t) if m['content_type']=='text/html' else t
        text=re.sub(r'\s+',' ',text)
        (dest/f'{i}.txt').write_text(text)
        m['matches']=len(re.findall('埋蔵文化|包蔵地|遺跡地図|埋文|遺跡の有無|文化財の所在',text))
        h['fetch']=m
        h['reason']='取得不能' if m['status']!='ok' else '関連語未検出' if not m['matches'] else '文脈確認候補'
    (dest/'log').write_text(json.dumps(dict(root=root,candidates=candidates),ensure_ascii=False))
if __name__=="__main__":
    p=json.loads((Path('SourceMetadata/recheck_517')/sys.argv[1]/'plan.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(10) as pool:list(pool.map(run,p['queries']))
