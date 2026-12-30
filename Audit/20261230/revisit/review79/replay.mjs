// Online retrieval adapter. Supply web_run and JSON log, store raw text privately.
// Replay does not change the saved rankings or replace the signed-off decisions.
const parse=r=>r.s.split(/\n-{8,}\n/).map(z=>{let m=z.match(/^([\s\S]*?) \((https?:[^\n]*)\)\n【(turn[^】]+)】/);return m?{title:m[1],url:m[2],ref:m[3],txt:z.slice(m[0].length)}:null}).filter(Boolean)
export async function replay(log, web_run){
const tools={mcp__codex_apps__search_service_web_run:web_run};
const web=async (a)=>{let at=new Date().toISOString(),s='';for(let i=0;i<3;i++){try{let r=await tools.mcp__codex_apps__search_service_web_run(a);s=r.content.map(x=>x.text||'').join('\n');if(!r.isError&&!/rate.limit|quota exceeded/i.test(s.slice(0,150)))break}catch(e){s=String(e)}await new Promise(r=>setTimeout(r,1500*(i+1)))}return {at,s}};
const search=[],docs={};
for(const q of log.queries){
 const r=await web({system2_search_query:[{q:q.q}],n_results:6,n_tokens:3400})
 search.push({q:q.q,at:r.at,hits:parse(r).map(({title,url},i)=>({rank:i+1,title,url}))})
}
for(const d of log.documents){
 const [,pattern,lineno]=d.id.split('/');
 docs[d.id]=await web({...pattern?{find:[{ref_id:d.url,pattern}]}:{open:[{ref_id:d.url,lineno:+lineno||null}]},n_tokens:6500})
}
return {search,docs}
}
