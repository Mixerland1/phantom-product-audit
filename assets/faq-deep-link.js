/* Reveal only an explicitly linked question; preserve native category navigation. */
(()=>{
 "use strict";
 function reveal(){
   let id;
   try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
   if(!/^faq-[a-z0-9-]+$/.test(id))return;
   const question=document.getElementById(id);
   if(!(question instanceof HTMLDetailsElement)||!question.classList.contains("faq-item"))return;
   const summary=question.querySelector("summary");
   if(!summary)return;
   question.open=true;
   summary.focus({preventScroll:true});
   question.scrollIntoView({block:"start",behavior:"instant"});
 }
 // Defer loads after shared navigation is mounted. On initial fragment navigation,
 // repeat only the scroll on load if images/layout have shifted.
 reveal();
 window.addEventListener("hashchange",reveal);
 window.addEventListener("load",()=>{const q=document.getElementById(location.hash.slice(1));if(q?.matches("details.faq-item[open]")&&q.contains(document.activeElement))q.scrollIntoView({block:"start",behavior:"instant"});},{once:true});
})();
