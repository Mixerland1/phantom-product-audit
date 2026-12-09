// Reproducible, source-only index. Run: node tools/build_support_search_index.mjs [--check]
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";
const root=fileURLToPath(new URL("../",import.meta.url));
const products=[
  [
    "support-phantom-cross.html",
    "Phantom Cross 5.5",
    3
  ],
  [
    "support-phantom-4.html",
    "Phantom 4.10",
    8
  ],
  [
    "support-phantom-active.html",
    "Phantom Active",
    14
  ],
  [
    "support-phantom-2.html",
    "Phantom 2.3",
    17
  ],
  [
    "support-phantom-ultra.html",
    "Phantom Ultra",
    2
  ],
  [
    "support-stantsiya-zapisi.html",
    "Станция записи",
    2
  ]
];
const manifests=["assets/support/pdf-manifest.json","assets/support/word-manifest.json","assets/support/legacy-media-manifest.json"];
const videos=["https://mdis.ru/upload/iblock/c92/c92d52d725a8b52f6388e629b0c1d53e.mp4","https://mdis.ru/upload/iblock/698/698df4b84c9601a56bd472681149a94c.mp4"];
function build(sources,products,manifests,videos){
 const fail=m=>{throw new Error(m)};
 const clean=s=>s.replace(/<[^>]*>/g," ").replace(/&(?:nbsp|#160|#x[aA]0);/g," ").replace(/&amp;/g,"&").replace(/&quot;/g,'"').replace(/&(?:laquo|raquo);/g,x=>x==="&laquo;"?"«":"»").replace(/&#(\d+);/g,(_,n)=>String.fromCodePoint(Number(n))).replace(/\s+/g," ").trim();
 const main=p=>sources[p].match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1]??fail("Missing main: "+p);
 const docs=new Map();
 for(const path of manifests)for(const d of JSON.parse(sources[path])){
   const key=d.path??d.target;
   if(docs.has(key)||!Number.isSafeInteger(d.bytes)||d.bytes<=0||! /^[0-9a-f]{64}$/.test(d.sha256))fail("Bad manifest row: "+key);
   docs.set(key,d);
 }
 if(docs.size!==44)fail("Expected 44 manifest records");
 const items=[],seen=new Set(),videoSeen=new Set();
 const nearest=(html,index,tag)=>[...html.slice(0,index).matchAll(new RegExp("<"+tag+"\\b[^>]*\\bid=\"([^\"]+)\"[^>]*>","gi"))].at(-1)?.[1];
 for(const [page,product,count] of products){
   items.push({kind:"product",title:product,href:page});
   const html=main(page);let n=0;
   for(const a of html.matchAll(/<article\b[^>]*>[\s\S]*?<\/article>/gi)){
     const links=[...a[0].matchAll(/<a\b[^>]*href="([^"]+\.(?:pdf|docx?|mp4|rar|zip))"[^>]*>([\s\S]*?)<\/a>/gi)];
     if(!links.length)continue;
     const heading=clean(a[0].match(/<h3\b[^>]*>([\s\S]*?)<\/h3>/i)?.[1]??"");
     if(!heading)fail("Missing document title: "+page);
     const ownId=a[0].match(/^<article\b[^>]*\bid="([^"]+)"/i)?.[1];
     const section=ownId??nearest(html,a.index,"section");
     const context=page+(section?"#"+section:"");
     let fields=[...a[0].matchAll(/<(?:p|span|div)\b[^>]*class="(?:doc-version|doc-date|doc-detail|document-attrs|original-title|filename)"[^>]*>([\s\S]*?)<\/(?:p|span|div)>/gi)].map(x=>clean(x[1])).filter(Boolean);
     // Previously verified metadata remains searchable, not a visible card requirement.
     const retainedDetails=a[0].match(/^<article\b[^>]*\bdata-search-details="([^"]*)"/i)?.[1];
     if(retainedDetails!==undefined)fields=retainedDetails?[clean(retainedDetails)]:[];
     // Preserve the original document label for search without duplicating visible card headings.
     const originalLabel=a[0].match(/^<article\b[^>]*\bdata-search-original-title="([^"]+)"/i)?.[1];
     if(originalLabel)fields.push(clean(originalLabel));
     for(const link of links){
       const href=link[1],ext=href.split(".").at(-1).toUpperCase(),d=docs.get(href);
       if(seen.has(href))fail("Duplicate file: "+href);seen.add(href);
       if(d){if(d.page!==page)fail("Wrong manifest page "+href);}
       else if(videos.includes(href)){videoSeen.add(href);}
       else fail("Unregistered document "+href);
       let title=heading,detail=fields.join(" · ");
       if(links.length>1){
         const before=a[0].slice(0,link.index);
         const year=clean(link[0].match(/\bdata-search-edition="([^"]+)"/i)?.[1]??[...before.matchAll(/<span>(Материал\s+[^<]+)<\/span>/g)].at(-1)?.[1]??"");
         if(!year)fail("Missing brochure edition "+href);
         const displayVersion=clean(link[0].match(/\bdata-display-version="([^"]+)"/i)?.[1]??"");
         title=heading+" – "+(displayVersion||year).toLowerCase();
         detail=clean(link[0].match(/\bdata-search-original-title="([^"]+)"/i)?.[1]??link[2]).replace(/\s*↗$/,"");
         if(displayVersion)detail=[year,detail].filter(Boolean).join(" · ");
       }
       const item={kind:"document",title,product,href,context,format:ext};
       if(d)item.bytes=d.bytes;
       if(detail)item.detail=detail;
       items.push(item);n++;
     }
   }
   if(n!==count)fail("Document count mismatch "+page+": "+n);
 }
 if(seen.size!==46||videoSeen.size!==2||[...docs.keys()].some(x=>!seen.has(x)))fail("Document inventory mismatch");
 const faq=main("faq.html");let count=0;
 for(const d of faq.matchAll(/<details\b[^>]*>[\s\S]*?<\/details>/gi)){
   const title=clean(d[0].match(/<summary\b[^>]*>([\s\S]*?)<\/summary>/i)?.[1]??"");
   const id=nearest(faq,d.index,"section");
   if(!title||!id)fail("Missing FAQ title or category");
   const questionId=d[0].match(/^<details\b[^>]*\bid="(faq-[a-z0-9-]+)"/i)?.[1];
   if(!questionId)fail("Missing stable FAQ anchor: "+title);
   const item={kind:"faq",title,href:"faq.html#"+questionId};
   const alias=d[0].match(/^<details\b[^>]*\bdata-search-alias="([^"]+)"/i)?.[1];
   if(alias)item.detail=clean(alias);
   items.push(item);count++;
 }
 if(count!==42||items.length!==94||new Set(items.filter(x=>x.kind==="faq").map(x=>x.title)).size!==42||new Set(items.filter(x=>x.kind==="faq").map(x=>x.href)).size!==42)fail("FAQ inventory mismatch");
 const resources=[
   ["support-certificate-grid","Сертификаты и лицензии",5],
   ["jump","Схемы подключения",4]
 ];
 for(const [cls,detail,expected] of resources){
   const nav=main(cls==="jump"?"connection-schemes.html":"support.html").match(new RegExp('<nav\\b[^>]*class="'+cls+'"[^>]*>([\\s\\S]*?)<\\/nav>','i'))?.[1]??fail("Missing resource grid: "+cls);
   const links=[...nav.matchAll(/<a\b[^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/gi)];
   if(links.length!==expected)fail("Resource count: "+cls);
   for(const a of links){
     const href=cls==="jump"?"connection-schemes.html"+a[1]:a[1],title=clean(a[2].replace(/<span\b[^>]*aria-hidden="true"[^>]*>[\s\S]*?<\/span>/gi,""));
     const [page,id]=href.split("#");
     if(!title||!id||!["certificates.html","rewards.html","connection-schemes.html"].includes(page)||!main(page).includes('id="'+id+'"'))fail("Bad resource target: "+href);
     items.push({kind:"resource",title,href,detail});
   }
 }

 for(const item of items)if(/&(?:[a-z]+|#\w+);/i.test([item.title,item.detail??""].join(" ")))fail("Unhandled HTML entity: "+item.title);
 return {schema:1,items};
}
const paths=[...products.map(p=>p[0]),...manifests,"faq.html","support.html","certificates.html","rewards.html","connection-schemes.html"];
const sources=Object.fromEntries(paths.map(p=>[p,readFileSync(resolve(root,p),"utf8")]));
const output=JSON.stringify(build(sources,products,manifests,videos),null,2)+"\n";
const target=resolve(root,"assets/support/search-index.json");
if(Buffer.byteLength(output)>102400)throw new Error("Index exceeds 100 KiB");
if(process.argv.includes("--check")){if(readFileSync(target,"utf8")!==output)throw new Error("Search index is stale");}else writeFileSync(target,output);
console.log("Support search index: 103 records (6 products, 46 documents, 42 FAQ, 9 resource categories)");
