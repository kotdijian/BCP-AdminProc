"""Re-fetch the A2 source and extract page/table context. Local cache only."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,subprocess as sp,re,hashlib,sys,concurrent.futures,html
from html.parser import HTMLParser
class Parser(HTMLParser):
    skip=False
    def handle_starttag(self,t,a):
        if t in ('script','style'): self.skip=True
        if t in ('br','p','div','tr','li','h1','h2','h3','h4'): self.out+='\n'
        if t in ('td','th'): self.out+=' | '
    def handle_endtag(self,t):
        if t in ('script','style'): self.skip=False
    def handle_data(self,d):
        if not self.skip:self.out+=d.strip()+' '
def fetch(item):
    uid,url=item
    d=Path('.a2')/uid
    d.mkdir(exist_ok=True,parents=True)
    meta=d/'meta.json'
    if meta.exists():return
    m=dict(url=url,time=datetime.now(timezone(timedelta(hours=9))).isoformat(timespec='seconds'),method='curl',ocr_pages=[],status='error',http=None,redirect=None,sha256=None,content_type=None)
    raw=d/'body'
    res=sp.run(['curl','-sSL','--max-time','22','--connect-timeout','10','--max-filesize','150000000','-o',str(raw),'-w','%{http_code} %{url_effective}',url],capture_output=True)
    m['curl_code']=res.returncode
    if res.stdout:
        code,final=res.stdout.decode().split(' ',1)
        m.update(http=int(code) or None,redirect=final.split('?')[0] if '?' in final else final)
    pages=[]
    if not res.returncode and raw.exists() and m['http']==200:
        data=raw.read_bytes()
        m['sha256']=hashlib.sha256(data).hexdigest()
        if b'%PDF-' in data[:1024]:
            m.update(content_type='application/pdf',method='curl + pdftotext -layout')
            r=sp.run(['pdftotext','-layout',str(raw),'-'],capture_output=True)
            pages=r.stdout.decode(errors='replace').rstrip('\f').split('\f')
        elif b'html' in data[:4000].lower():
            p=Parser()
            p.out=''
            for enc in ('utf8','cp932','euc_jp','utf8'):
                try:s=data.decode(enc);break
                except UnicodeError:s=data.decode(errors='replace')
            p.feed(s)
            pages=[p.out]
            m.update(content_type='text/html',method='curl + HTMLParser')
    pat=re.compile('埋蔵文化|包蔵地|埋文|遺跡の有無|遺跡地図|文化財の所在')
    contexts=[]
    for i,page in enumerate(pages,1):
        lines=[re.sub(r'\s+',' ',s).strip() for s in page.splitlines() if s.strip()]
        for j,s in enumerate(lines):
            if pat.search(re.sub(r'\s','',s)):
                contexts.append([i,j,s,'\n'.join(lines[max(0,j-3):j+5])])
    if any(s.strip() for s in pages):m['status']='ok'
    m.update(pages=len(pages),matches=len(contexts),match_pages=sorted(set(c[0] for c in contexts)))
    (d/'text').write_text('\f'.join(pages))
    (d/'contexts').write_text(json.dumps(contexts,ensure_ascii=False))
    meta.write_text(json.dumps(m,ensure_ascii=False))
if __name__=='__main__':
    plan=json.loads((Path('SourceMetadata/recheck_517')/sys.argv[1]/'plan.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(10) as pool:list(pool.map(fetch,plan['references'].items()))
