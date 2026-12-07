/* Certificate-page keyboard focus correction; no pointer scroll or focus changes. */
(()=>{
 "use strict";
 document.addEventListener("focusin",event=>{
   const target=event.target;
   if(!(target instanceof HTMLElement)||!target.matches("main a,main summary,main button"))return;
   requestAnimationFrame(()=>requestAnimationFrame(()=>{
     if(document.activeElement!==target||!target.matches(":focus-visible"))return;
     const r=target.getBoundingClientRect();
     const head=document.querySelector(".site-header");
     const h=head?.getBoundingClientRect();
     const headBottom=h&&h.top<=12?Math.max(0,h.bottom):0;
     const strip=document.querySelector(".support-context-switcher")?.getBoundingClientRect();
     const stripBottom=strip&&strip.top<=headBottom+2&&strip.bottom>0?strip.bottom:0;
     const top=Math.max(headBottom,stripBottom)+12;
     const bottom=window.innerHeight-12;
     let delta=0;
     if(r.top<top||r.height>bottom-top)delta=r.top-top;
     else if(r.bottom>bottom)delta=r.bottom-bottom;
     if(Math.abs(delta)>1)window.scrollBy({top:delta,behavior:"instant"});
   }));
 });
})();
