/* Page-local correction for keyboard focus; pointer activation and native links stay intact. */
(()=>{
 "use strict";
 document.addEventListener("focusin",event=>{
   const target=event.target;
   if(!(target instanceof HTMLElement)||!target.matches("main a:not(.scheme-image-link),main button"))return;
   requestAnimationFrame(()=>requestAnimationFrame(()=>{
     if(document.activeElement!==target||!target.matches(":focus-visible"))return;
     const r=target.getBoundingClientRect();
     const h=document.querySelector(".site-header")?.getBoundingClientRect();
     const headBottom=h&&h.top<=12?Math.max(0,h.bottom):0;
     const strip=document.querySelector(".support-context-switcher")?.getBoundingClientRect();
     const stripBottom=strip&&strip.top<=headBottom+2&&strip.bottom>0?strip.bottom:0;
     const top=Math.max(headBottom,stripBottom)+12,bottom=innerHeight-12;
     let delta=0;
     if(r.top<top||r.height>bottom-top)delta=r.top-top;
     else if(r.bottom>bottom)delta=r.bottom-bottom;
     if(Math.abs(delta)>1)scrollBy({top:delta,behavior:"instant"});
   }));
 });
})();

/* Native modal viewer. The preview stays compact; full resolution is retained. */
(()=>{
 "use strict";
 const dialog=document.querySelector("#scheme-viewer");
 if(!dialog||typeof dialog.showModal!=="function")return;
 const stage=dialog.querySelector(".scheme-viewer-stage"),canvas=dialog.querySelector(".scheme-viewer-canvas"),title=dialog.querySelector("#scheme-viewer-title"),scale=dialog.querySelector(".scheme-viewer-scale"),out=dialog.querySelector('[data-viewer="out"]'),inc=dialog.querySelector('[data-viewer="in"]'),close=dialog.querySelector('[data-viewer="close"]');
 let image=null,opener=null,previewWidth=0,width=0,fit=0,scrollYBefore=0,scrollXBefore=0;
 const ratio=1448/1086,nativeWidth=1448;
 const measure=()=>Math.max(1,Math.floor(Math.min(stage.clientWidth-24,(stage.clientHeight-24)*ratio)));
 const maximum=()=>Math.max(nativeWidth*3,fit*3);
 const minimum=()=>Math.min(fit,Math.max(1,previewWidth));
 function resize(next,center=true){
   const oldWidth=image.getBoundingClientRect().width||next;
   const x=(stage.scrollLeft+stage.clientWidth/2)/Math.max(stage.scrollWidth,oldWidth);
   const y=(stage.scrollTop+stage.clientHeight/2)/Math.max(stage.scrollHeight,oldWidth/ratio);
   width=Math.round(Math.min(maximum(),Math.max(minimum(),next)));
   image.style.width=width+"px";
   scale.textContent=Math.round(width/nativeWidth*100)+"%";
   out.disabled=width<=minimum()+1;inc.disabled=width>=maximum()-1;
   image.style.cursor=inc.disabled?"default":"zoom-in";
   if(center){stage.scrollLeft=Math.max(0,stage.scrollWidth*x-stage.clientWidth/2);stage.scrollTop=Math.max(0,stage.scrollHeight*y-stage.clientHeight/2);}
   else{stage.scrollLeft=0;stage.scrollTop=0;}
 }
 function open(link){
   const figure=link.closest("figure"),preview=figure.querySelector(".scheme-image");
   opener=figure.querySelector(".scheme-fullsize");
   previewWidth=preview.getBoundingClientRect().width;
   scrollYBefore=window.scrollY;scrollXBefore=window.scrollX;
   title.textContent=figure.closest("section").querySelector("h2").textContent;
   image=document.createElement("img");image.className="scheme-viewer-image";image.width=1448;image.height=1086;image.alt=preview.alt;image.src=link.href;canvas.replaceChildren(image);
   dialog.showModal();document.documentElement.classList.add("scheme-viewer-open");
   fit=measure();resize(Math.max(fit,Math.ceil(previewWidth*1.15)),false);
   close.focus({preventScroll:true});
 }
 document.querySelectorAll(".scheme-image-link,.scheme-fullsize").forEach(link=>{
   link.addEventListener("click",event=>{
     if(event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
     event.preventDefault();open(link);
   });
 });
 dialog.addEventListener("click",event=>{
   const action=event.target.closest("[data-viewer]")?.dataset.viewer;
   if(action==="close")dialog.close();
   if(action==="in")resize(width*1.35);
   if(action==="out")resize(width/1.35);
   if(action==="fit"){fit=measure();resize(fit,false);}
 });
 canvas.addEventListener("click",event=>{if(event.target===image)resize(width*1.35);});
 dialog.addEventListener("keydown",event=>{
   if(event.key==="+"||event.key==="="){event.preventDefault();resize(width*1.35);}
   if(event.key==="-"){event.preventDefault();resize(width/1.35);}
   if(event.key==="0"){event.preventDefault();fit=measure();resize(fit,false);}
 });
 window.addEventListener("resize",()=>{if(dialog.open){const oldFit=fit;fit=measure();resize(Math.max(fit,width*fit/Math.max(1,oldFit)));}});
 dialog.addEventListener("close",()=>{
   document.documentElement.classList.remove("scheme-viewer-open");
   canvas.replaceChildren();image=null;
   if(opener){opener.focus({preventScroll:true});window.scrollTo({left:scrollXBefore,top:scrollYBefore,behavior:"instant"});}
   opener=null;
 });
})();
