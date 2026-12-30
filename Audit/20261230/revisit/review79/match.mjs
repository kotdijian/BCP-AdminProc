// Input: registered excerpts and object {documentKey: webText}. Service line numbers, not PDF printed pages.
export const normalize=t=>t.normalize('NFKC').replace(/〔(前略|後略|関連記載|検索抄録)〕|外部リンク|新しいウィンドウで開きます|[\p{P}\p{S}\s\u200b]/gu,'');
export const linesOf=s=>s.split('\n').filter(x=>/^L\d+/.test(x)&&!x.includes(': URL:')).map(l=>[l.split(':')[0],l.replace(/^L\d+(?:@P[\d-]+)?:\s*/,'').replace(/【\d+†([^】†]*)(†[^】]*)?】/g,'$1')]);
export function compare(old,documents){
const norm=normalize,lines=linesOf,docs=Object.entries(documents);
return old.map(t=>t.split('〔略〕').filter(x=>norm(x)).map(p=>{for(let [k,s] of docs){let l=lines(s),a=l.map(x=>norm(x[1])),pos=a.join('').indexOf(norm(p));if(pos>=0){let z=0,b=l.filter((x,j)=>{let start=z;z+=a[j].length;return z>pos&&start<pos+norm(p).length});return k+' '+b[0][0]+'-'+b.at(-1)[0]}}return null}))
}
