/* Certificate-page keyboard focus correction; no pointer scroll or focus changes. */
(()=>{
 "use strict";
 document.addEventListener("focusin",event=>{
   const target=event.target;
   if(!(target instanceof HTMLElement)||!target.matches("main a,main summary,main button"))return;
   requestAnimationFrame(()=>requestAnimationFrame(()=>{
     if(document.activeElement!==target||!target.matches(":focus-visible"))return;
     const r=target.getBoundingClientRect();
     const top=Math.max(0,...Array.from(document.querySelectorAll(".site-header,.support-context-switcher"),e=>{const b=e.getBoundingClientRect();return b.top<=12?b.bottom:0}))+12;
     const bottom=window.innerHeight-12;
     let delta=0;
     if(r.top<top||r.height>bottom-top)delta=r.top-top;
     else if(r.bottom>bottom)delta=r.bottom-bottom;
     if(Math.abs(delta)>1)window.scrollBy({top:delta,behavior:"instant"});
   }));
 });
})();
