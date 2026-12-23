// Build the local site search index from actual public HTML.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";
const root=fileURLToPath(new URL("../",import.meta.url));
const clean=s=>s.replace(/<!--[\s\S]*?-->/g," ").replace(/<(?:script|style|svg|template)\b[^>]*>[\s\S]*?<\/(?:script|style|svg|template)>/gi," ").replace(/<[^>]*>/g," ").replace(/&(?:nbsp|#160|#x[aA]0);/g," ").replace(/&amp;/g,"&").replace(/&quot;/g,'"').replace(/&laquo;/g,"«").replace(/&raquo;/g,"»").replace(/&ndash;/g,"–").replace(/&mdash;/g,"—").replace(/&#(\d+);/g,(_,n)=>{try{return String.fromCodePoint(Number(n))}catch{return " "}}).replace(/&#x([a-f0-9]+);/gi,(_,n)=>{try{return String.fromCodePoint(parseInt(n,16))}catch{return " "}}).replace(/\s+/g," ").trim();
const indexPage=(p,html)=>{const main=html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1]??html.match(/<body\b[^>]*>([\s\S]*?)<\/body>/i)?.[1];const title=clean(html.match(/<title\b[^>]*>([\s\S]*?)<\/title>/i)?.[1]??"");const detail=clean(html.match(/<meta\s+name=["']description["']\s+content=["']([^"']*)["']/i)?.[1]??"");if(!main||!title)throw Error("Missing main/title "+p);return {kind:"page",title:title.replace(/\s*[|–—]\s*МДИС\s*$/i,""),href:p,detail,searchText:clean(main)}};
const isPublic=p=>/^[a-z0-9-]+\.html$/.test(p)&&!["migration-progress.html","attestation-fsk-ees.html","services.html","documentation.html","phantom-asr.html"].includes(p);
const names=readdirSync(root).filter(p=>p.endsWith(".html")).sort();
for(let i=0;i<names.length;i+=12){
 const items=names.slice(i,i+12).filter(isPublic).map(p=>indexPage(p,readFileSync(resolve(root,p),"utf8")));
 const output=JSON.stringify({schema:1,items},null,2)+"\n";
 const target=resolve(root,"assets/support/site-search-index-"+(i/12+1)+".json");
 if(process.argv.includes("--check")){if(readFileSync(target,"utf8")!==output)throw Error("Site search index is stale: "+target);}else writeFileSync(target,output);
}
const manifest=JSON.stringify({schema:1,parts:Math.ceil(names.length/12),count:names.filter(isPublic).length},null,2)+"\n";
const target=resolve(root,"assets/support/site-search-index.json");
if(process.argv.includes("--check")){if(readFileSync(target,"utf8")!==manifest)throw Error("Site search manifest stale");}else writeFileSync(target,manifest);
console.log("Site search index: "+names.filter(isPublic).length+" public pages");
