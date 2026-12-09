/* Page-owned local title/metadata search. No query transmission or storage. */
(() => {
"use strict";
function normalize(value){
 return String(value??"").normalize("NFKC").toLowerCase().replace(/ё/g,"е").replace(/фантом/g,"phantom");
}
function tokens(value){
 return (normalize(value).match(/[a-zа-я0-9]+(?:\.[0-9]+)*/g)??[]).map(word=>/^обнов(?:л|и)/.test(word)?"обнов":/^сертификат(?:ы|а|ов|ам|ами|ах)?$/.test(word)?"сертификат":/^схем(?:а|ы|у|е|ой|ам|ами|ах)?$/.test(word)?"схем":/^лицензи(?:я|и|ю|ей|й|ям|ями|ях)$/.test(word)?"лицензи":/^компресси(?:я|и|ю|ей|й)$/.test(word)||/^сжати(?:е|я|ю|ем|и)$/.test(word)?"сжатие":word);
}
function rankSearch(items,query){
 const q=tokens(query);if(!q.length)return [];
 const same=(term,word)=>word===term||(/^\d+(?:\.\d+)*$/.test(term)?word.startsWith(term+"."):(term.length>=4&&word.startsWith(term)));
 return items.flatMap((item,i)=>{
   const title=tokens(item.title), product=tokens(item.product), detail=tokens(item.detail), meta=tokens(item.format);
   const fields=[title,product,detail,meta,tokens(item.searchText)];
   if(!q.every(t=>fields.some(f=>f.some(w=>same(t,w)))))return [];
   let score=q.reduce((n,t)=>n+(title.includes(t)?12:title.some(w=>same(t,w))?8:product.includes(t)?6:product.some(w=>same(t,w))?4:detail.includes(t)?3:2),0);
   if(q.join(" ")===title.join(" "))score+=100;
   if(item.kind==="product")score+=8;
   return [{item,score,i}];
 }).sort((a,b)=>b.score-a.score||a.i-b.i).map(x=>x.item);
}
const pages=new Set(["support-phantom-cross.html","support-phantom-4.html","support-phantom-active.html","support-phantom-2.html","support-phantom-ultra.html","support-stantsiya-zapisi.html"]);
const external=new Set(["https://mdis.ru/upload/iblock/c92/c92d52d725a8b52f6388e629b0c1d53e.mp4","https://mdis.ru/upload/iblock/698/698df4b84c9601a56bd472681149a94c.mp4"]);
const resourceHrefs=new Set(["certificates.html#rosseti","certificates.html#certificates","certificates.html#software-registration","certificates.html#licenses","certificates.html#diplomas","connection-schemes.html#ip-principle","connection-schemes.html#tricom","connection-schemes.html#minicom","connection-schemes.html#protocols"]);
const validContext=value=>typeof value==="string"&&pages.has(value.split("#")[0])&&/^[a-z0-9-]+\.html(?:#[a-z0-9-]+)?$/.test(value);
function valid(item){
 if(!item||typeof item.title!=="string"||!item.title.trim()||typeof item.href!=="string")return false;
 if(item.kind==="product")return pages.has(item.href);
 if(item.kind==="faq")return /^faq\.html#faq-[a-z0-9-]+$/.test(item.href);
 if(item.kind==="resource")return resourceHrefs.has(item.href)&&typeof item.detail==="string";
 if(item.kind!=="document"||typeof item.product!=="string"||!validContext(item.context))return false;
 const page=item.context.split("#")[0].replace(/\.html$/,"");
 if(external.has(item.href))return item.format==="MP4";
 return item.href.startsWith("assets/support/"+page+"/")&&/^assets\/support\/[a-z0-9-]+\/[a-z0-9._-]+\.(?:pdf|docx?|rar|zip)$/i.test(item.href)&&Number.isSafeInteger(item.bytes)&&item.bytes>0&&item.format===item.href.split(".").at(-1).toUpperCase();
}
const form=document.getElementById("support-search-form");
const input=document.getElementById("support-search-query");
const region=document.getElementById("support-search-results");
const heading=document.getElementById("support-results-heading");
const status=document.getElementById("support-results-status");
const list=document.getElementById("support-results-list");
const clear=document.getElementById("support-search-clear");
const unavailable=document.getElementById("support-search-unavailable");
if(!form||!input||!region||!heading||!status||!list||!clear||!unavailable)return;
const el=(tag,cls,value)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(value!==undefined)n.textContent=value;return n;};
const materials=document.querySelector("main[data-search-scope]")?.dataset.searchScope==="materials";
const groups=materials?[["product","Документация по продуктам"],["document","Документы и видео"],["resource","Схемы подключения"]]:[["faq","Вопросы и ответы"],["page","Страницы сайта"],["product","Документация по продуктам"],["document","Документы и видео"],["resource","Сертификаты и схемы"]];
const size=bytes=>new Intl.NumberFormat("ru-RU",{maximumFractionDigits:2}).format(bytes>=1000000?bytes/1000000:bytes/1000)+(bytes>=1000000?" МБ":" КБ");
function render(items){
 list.replaceChildren();
 for(const [kind,label] of groups){
   const subset=items.filter(x=>x.kind===kind);if(!subset.length)continue;
   const group=el("div","support-result-group");group.append(el("h3","support-result-title",label));
   const ul=el("ul","support-result-list");
   for(const item of subset){
     const li=el("li","support-result-item"),link=el("a","support-result-link",item.title);
     link.href=item.href;
     if(kind==="document"){
       if(item.format==="MP4"){
         link.dataset.documentVideo="";link.dataset.videoTitle=item.title;link.setAttribute("aria-haspopup","dialog");link.setAttribute("aria-label","Смотреть "+item.title);
       }else if(item.format==="PDF"){
         link.target="_blank";link.rel="noopener noreferrer";link.setAttribute("aria-label",item.title+" (в новой вкладке)");
       }else{
         link.download="";link.setAttribute("aria-label","Скачать "+item.title);
       }
       const arrow=el("span","support-external-arrow",item.format==="MP4"?" ▷":item.format==="PDF"?" ↗":" ↓");arrow.setAttribute("aria-hidden","true");link.append(arrow);
       const meta=[item.product,item.format,item.bytes?size(item.bytes):"Оригинал на mdis.ru"].filter(Boolean).join(" · ");
       li.append(link,el("p","support-result-meta",meta));
       // Document details are search aliases, not additional visible metadata.
       const context=el("a","support-context-link","В разделе "+item.product);context.href=item.context;li.append(context);
     }else{
       li.append(link);if(kind==="faq")li.append(el("p","support-result-meta","Открыть ответ"));if((kind==="resource"||kind==="page")&&item.detail)li.append(el("p","support-result-meta",item.detail));
     }
     ul.append(li);
   }
   group.append(ul);list.append(group);
 }
 if(!items.length){
   const p=el("p","support-result-meta",materials?"Попробуйте другое название или выберите систему в меню.":"Попробуйте изменить запрос.");
   const a=el("a","support-context-link","Документация");a.href="support-phantom-cross.html#documentation-menu";a.dataset.openSiteMenu="Документация";
   const b=el("a","support-context-link","Обратиться в поддержку");b.href=materials?"support.html#contact":"#contact";
   const actions=el("div","support-inline");actions.append(a,b);list.append(p,actions);
 }
}
fetch("assets/support/search-index.json?v=20261209-doc-reference-final",{credentials:"same-origin",cache:"default",redirect:"error"})
 .then(response=>{if(!response.ok)throw Error("Index response");return response.json();})
 .then(data=>{
   if(data.schema!==1||!Array.isArray(data.items)||data.items.length!==103||!data.items.every(valid))throw Error("Index validation");
   if(data.items.filter(x=>x.kind==="product").length!==6||data.items.filter(x=>x.kind==="document").length!==46||data.items.filter(x=>x.kind==="faq").length!==42||data.items.filter(x=>x.kind==="resource").length!==9||new Set(data.items.filter(x=>x.kind==="faq"||x.kind==="resource").map(x=>x.href)).size!==51)throw Error("Index inventory");
   let sitePromise=null, generation=0;
   const fetchIndex=async path=>{const r=await fetch(path,{credentials:"same-origin",redirect:"error"});if(!r.ok)throw Error("Site index response");return r.json()};
   const siteItems=()=>sitePromise??=(fetchIndex("assets/support/site-search-index.json?v=20261209-doc-reference-final").then(async manifest=>{
     if(manifest.schema!==1||!Number.isInteger(manifest.parts)||manifest.parts<1||manifest.parts>100||!Number.isInteger(manifest.count)||manifest.count<1)throw Error("Site index manifest");
     const parts=await Promise.all(Array.from({length:manifest.parts},(_,i)=>fetchIndex("assets/support/site-search-index-"+(i+1)+".json?v=20261209-doc-reference-final")));
     if(parts.some(p=>p.schema!==1||!Array.isArray(p.items)))throw Error("Site index shard");
     const items=parts.flatMap(p=>p.items);
     if(items.length!==manifest.count||new Set(items.map(x=>x.href)).size!==items.length||!items.every(x=>x.kind==="page"&&typeof x.title==="string"&&x.title.trim()&&typeof x.searchText==="string"&&/^[a-z0-9-]+\.html$/.test(x.href)&&!["migration-progress.html","attestation-fsk-ees.html","services.html","documentation.html"].includes(x.href)))throw Error("Site index validation");
     return items;
   }).catch(e=>{sitePromise=null;throw e}));
   form.addEventListener("submit",async event=>{
     event.preventDefault();
     if(!tokens(input.value).length){input.setCustomValidity("Введите поисковый запрос");input.reportValidity();return;}
     input.setCustomValidity("");
     const current=++generation, query=input.value;
     region.hidden=false;region.setAttribute("aria-busy","true");list.replaceChildren();status.textContent="Поиск…";
     let corpus;
     try{
       corpus=materials?data.items.filter(x=>x.kind==="document"||x.kind==="product"||(x.kind==="resource"&&x.href.startsWith("connection-schemes.html#"))):[...data.items,...await siteItems()];
     }catch(error){if(current!==generation)return;region.removeAttribute("aria-busy");status.textContent="Поиск временно недоступен. Попробуйте ещё раз.";return;}
     if(current!==generation)return;
     region.removeAttribute("aria-busy");
     const items=rankSearch(corpus,query);
     render(items);status.textContent=items.length?"Найдено: "+items.length:"Ничего не найдено";
     region.hidden=false;heading.focus({preventScroll:true});region.scrollIntoView({block:"start",behavior:"instant"});
   });
   input.addEventListener("input",()=>input.setCustomValidity(""));
   clear.addEventListener("click",()=>{generation++;region.removeAttribute("aria-busy");form.reset();input.setCustomValidity("");region.hidden=true;list.replaceChildren();status.textContent="";input.focus();});
   form.hidden=false;
 }).catch(()=>{unavailable.hidden=false;});
})();
