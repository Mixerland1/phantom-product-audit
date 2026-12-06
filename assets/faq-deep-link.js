/* Reveal only an explicitly linked question; preserve native category navigation. */
(()=>{
 "use strict";
 function target(){
   let id;
   try{id=decodeURIComponent(location.hash.slice(1));}catch{return null;}
   if(!/^faq-[a-z0-9-]+$/.test(id))return null;
   const question=document.getElementById(id);
   return question instanceof HTMLDetailsElement&&question.classList.contains("faq-item")?question:null;
 }
 function reveal(){
   const question=target();
   if(!question)return;
   question.open=true;
   // Native fragment navigation can reset focus after deferred scripts. Focus
   // after the browser has settled the fragment and sticky layout.
   requestAnimationFrame(()=>requestAnimationFrame(()=>{
     if(target()!==question||!question.open)return;
     const summary=question.querySelector("summary");
     if(!summary)return;
     summary.focus({preventScroll:true});
     question.scrollIntoView({block:"start",behavior:"instant"});
   }));
 }
 const initial=target();
 if(initial)initial.open=true;
 if(document.readyState==="complete")reveal();
 else window.addEventListener("load",()=>{
   if(target()===initial&&initial?.open)reveal();
 },{once:true});
 window.addEventListener("hashchange",reveal);
})();
