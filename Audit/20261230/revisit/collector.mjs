// Supply async web_run(args) returning {content:[{text}], isError}.
// row: {uid,p,n,old,urls,dom}; idx starts at 0. Private working cache only.
// For additional targeted queries pass previous result and extra={q,choose:[1,2]}.
export async function collect(row,idx,web_run,previous=null,extra=null){
const tools={mcp__codex_apps__search_service_web_run:web_run}, cache={},store=(k,v)=>{cache[k]=v};
const web=async (a)=>{let at=new Date().toISOString(),s='';for(let i=0;i<3;i++){try{let r=await tools.mcp__codex_apps__search_service_web_run(a);s=r.content.map(x=>x.text||'').join('\n');if(!r.isError&&!/rate.limit|quota exceeded/i.test(s.slice(0,150)))break}catch(e){s=String(e)}await new Promise(r=>setTimeout(r,1500*(i+1)))}return {at,s}};
const parse=r=>r.s.split(/\n-{8,}\n/).map(z=>{let m=z.match(/^([\s\S]*?) \((https?:[^\n]*)\)\n【(turn[^】]+)】/);return m?{title:m[1],url:m[2],ref:m[3],txt:z.slice(m[0].length)}:null}).filter(Boolean);
const one=async (row,idx)=>{
let {uid,p,n,old,urls,dom}=row,site=dom.replace(/^www\d*\./,'').replace(/^(dokyoi|bunka|kyoiku)\./,''),shared=/g-reiki|e-tumo/.test(site),clean=t=>t.normalize('NFKC').replace(/[\s。、，,・「」：:()【】.""'|]/g,''),tidy=t=>t.replace(/[\x00-\x1f]+/g,' ').replace(/\s+/g,' ').trim().slice(0,115),topic=/埋蔵|包蔵|遺跡|文化財|歴史民俗|歴史民族/,action=/照会|確認|相談|事前|該当|協議|問合|問い合|窓口|有無|申請|地図|取扱|届出|取り扱|回答/,result=extra?previous.capture:{uid,queries:[],docs:[]},raw=extra?previous.rawText:{},base=u=>u.split('#')[0],host=u=>u.split('/')[2]?.toLowerCase(),same=u=>host(u)==site||host(u)?.endsWith('.'+site),get=async (url,via,find='',lineno=null)=>{
let q=find?{find:[{ref_id:base(url),pattern:find}]}:{open:[{ref_id:url,lineno}]},r=await web({...q,n_tokens:6000}),s=r.s,k='D'+(result.docs.length+1),lines=s.split('\n').filter(l=>/^L\d+/.test(l)).map(l=>l.replace(/^L\d+(?:@P[\d-]+)?:\s*/,'').replace(/【\d+†([^】]*)】/g,'$1').trim()).filter(l=>l&&!l.startsWith('URL:')),txt=lines.join(' '),norm=clean(txt),hits=old.map((x,i)=>norm.includes(clean(x))?i+1:0).filter(Boolean),page=s.match(/Content type: ([^;\n]+)/)?.[1]||'',title=tidy(s.split('\n【')[0].split(' (http')[0]),err=!lines.length,dept=lines.filter(l=>/(文化財|文化振興|生涯学習|社会教育|文化スポーツ|教育委員会|教育部|教育課|歴史|都市計画|開発指導|建設|まちづくり|建築指導|郷土|博物館|文化政策|文化遺産|文化芸術|教育総務|文化.*係)/.test(l)&&/(課|係|センター|館|室|委員会|担当|グループ|チーム)/.test(l)),date=lines.filter(l=>/(更新|掲載|公開|改正|施行|改訂|改定|現在|発行|作成|制定|以前|以降|から|より)/.test(l)&&/([12][09]\d\d|平成|令和|昭和|２０|１９)/.test(l)),scores=lines.map((l,i)=>({l,i,s:(topic.test(l)?4:0)+(action.test(l)?3:0)+(/照会|確認|該当|問合|問い合|協議|有無/.test(l)?3:0)+(/必ず|全て|すべて|以外|外で|不明|不要|対象地|隣接|地番|位置図|かどうか|あらかじめ|事前に/.test(l)?3:0)+(/FAX|ファクス|ファックス|メール|電子申請|来庁|電話|窓口/.test(l)?2:0)+(l.length>24?1:0)})).sort((a,b)=>b.s-a.s),loc=new Set();for(let {i,s} of scores.slice(0,5))if(s>=5)for(let a of [i-1,i,i+1])if(lines[a])loc.add(a)
let detail=[...loc].sort((a,b)=>a-b).map(i=>lines[i].slice(0,340)).join('\n').slice(0,2450);let record={k,url,via,find,lineno,at:r.at,format:page,title:err?'':title,lines:lines.length,hits,dept:[...new Set(dept)].sort((a,b)=>a.length-b.length).slice(0,7).map(l=>l.slice(0,130)),date:date.slice(0,7).map(l=>l.slice(0,150)),detail,status:!err?'部分本文':/Internal Error|not accessible|Failed to fetch/.test(s)?'取得不能':'本文未確認',err:err?tidy(s.split('\n').pop()).slice(0,90):'',top:scores.filter(x=>x.s>=7).slice(0,4).map(x=>x.l.slice(0,140))}
raw[k]=s;result.docs.push(record);return record}
async function search(q){let r=await web({system2_search_query:[{q}],n_results:5,n_tokens:2700}),h=parse(r),key='Q'+(result.queries.length+1);raw[key]=r.s;let rows=h.map((x,i)=>({key:key+'.'+(i+1),title:tidy(x.title),url:x.url,rank:i+1,topic:topic.test(x.title+x.txt.replace(/^[\s\S]*?Source query: [^;]+; /,'')),official_domain:same(x.url)}));result.queries.push({q,at:r.at,hits:rows,status:rows.length?'返却':/Empty search results|No results/.test(r.s)?'0件':'応答要確認'});return rows}
if(shared)site=({明和町:'town.meiwa.gunma.jp',道志村:'vill.doshi.lg.jp',彦根市:'city.hikone.lg.jp',千葉県:'pref.chiba.lg.jp'})[n];let domain='site:'+site+' ',name=(p==n?n:p+' '+n),q=domain+name+' 埋蔵文化財 包蔵地 照会 確認 工事'
if(extra){let hits=await search(extra.q);for(let i of extra.choose){let h=hits[i-1];if(h?.official_domain)await get(h.url,h.key)}store('raw'+uid,raw);return result}
let hits=await search(q)
for(let url of urls){let d=await get(url,'original');if((/\.pdf/i.test(url)||d.format.includes('pdf'))&&d.hits.length<old.length){let f=old.find((x,i)=>!d.hits.includes(i+1))?.match(/[\p{Script=Han}\p{Script=Hiragana}]{4,}/u)?.[0]?.slice(0,9)||'埋蔵文化財';await get(url,'pdf_find',f)}}
for(let d of result.docs.slice())if(d.find&&d.lines>0&&d.lines<=3&&!d.hits.length){let line=raw[d.k].match(/Substring at L(\d+)/)?.[1];if(line)await get(base(d.url),'context',null,Number(line))}
let ok=()=>result.docs.some(d=>d.hits.length>0),more=idx>=135||!ok()||!hits.some(h=>h.topic&&h.official_domain)
if(more)hits.push(...await search(domain+name+' "埋蔵文化財" 開発 事前協議 手続き 教育委員会'))
let selected=0
for(let h of hits.filter(h=>h.official_domain&&h.topic).sort((a,b)=>(Number(topic.test(b.title))*4+Number(action.test(b.title)))-(Number(topic.test(a.title))*4+Number(action.test(a.title))))){
if(result.docs.some(d=>base(d.url)==base(h.url)||d.lines&&base(d.url).replace(/^https?:\/\/(www\d*\.)?/,'')==base(h.url).replace(/^https?:\/\/(www\d*\.)?/,'')))continue
if(selected>=(more?2:1))break
selected++;await get(h.url,h.key)}
store('raw'+uid,raw);store('res'+uid,result);return result};
const capture=await one(row,idx);return {capture,rawText:cache["raw"+row.uid]}
}
export function compact(row,capture,rawText,note){
const load=k=>k.startsWith('res')?structuredClone(capture):rawText;
return ((r,review='')=>{
let a=load('res'+r.uid),raw=load('raw'+r.uid)
for(let d of a.docs){
 let lines=raw[d.k].split('\n').filter(l=>/^L\d+/.test(l)).map(l=>l.replace(/^L\d+(?:@P[\d-]+)?:\s*/,'').replace(/【\d+†([^】]*)】/g,'$1').trim()).filter(l=>l&&!l.startsWith('URL:')),f=lines.filter(x=>/掲載日|更新日|公開日|最終更新|日更新|年.*月.*日施行|年.*月.*日改正|年月日：|年.*月.*日現在/.test(x)&&/[0-9０-９]/.test(x)&&x.length<85),date=f[0]||d.date.find(l=>l.length<72&&/令和|平成|昭和|20\d\d年/.test(l))||lines.find(l=>/^(平成|令和|20\d\d年|昭和).{0,13}(日|月)$/.test(l))||'',deps=d.dept.filter(x=>x.length<=55&& !/行う|工事|場合|誤り|[\d０-９]{3}|記事一覧|窓口に|願い|埋蔵文化財の|場合|^.*>/.test(x)),dpt=deps.find(x=>/文化財.*[課係室]|生涯学習課|社会教育課|教育.*文化財|文化.*課|歴史.*館|埋蔵文化財センター/.test(x))||deps.find(x=>/教育委員会|課|係/.test(x))||''
let sentences=lines.flatMap(l=>l.split(/(?<=。)/)).map(l=>l.trim()).filter(l=>l.length>=9&&l.length<230&&!/URL|https?:|Copyright|サイト内検索/.test(l)),context=/埋蔵|包蔵|遺跡|文化財|史跡/.test(d.title+' '+d.detail),snips=sentences.map(l=>[l,(/埋蔵|包蔵|遺跡/.test(l)?4:0)+(/照会|該当|問い合|問合|有無|協議/.test(l)?4:0)+(/必ず|あらかじめ|隣接|近接|全て|すべて|不明|不要|範囲外|事前|確認/.test(l)?3:0)+(/連絡|地図|窓口|電話|FAX|ファクス|メール|電子申請|ファックス/.test(l)?2:0)+(/計画|場合|工事|建設|開発/.test(l)?2:0)]).filter(([l,s])=>s>=7&&context&&(/埋蔵|包蔵|遺跡/.test(l)||/埋蔵|包蔵|遺跡/.test(d.title))).sort((a,b)=>b[1]-a[1])
let excerpt=snips[0]?.[0]||'',line=lines.find(l=>excerpt&&l.includes(excerpt))
d.anchor=excerpt.slice(0,85);d.truncated=excerpt.length>85;d.locator=line?raw[d.k].split('\n').find(x=>x.includes(excerpt))?.match(/^L\d+(?:@P[\d-]+)?/)?.[0]||'':''
d.department_hint=dpt;d.date_hint=date;d.redirect=null;d.http_status=null;d.hash=null;d.ocr=false
delete d.top;delete d.date;delete d.dept;delete d.detail;delete d.err
}
return {...a,review}
})(row,note)
}
