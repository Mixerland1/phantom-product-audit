/* Support hub decorative motion. Static scene without JS; respect motion preference and pause off screen. */
(()=>{
  "use strict";
  const hero=document.querySelector(".support-hub > .support-hero");
  const button=hero?.querySelector(".support-motion-toggle");
  if(!hero||!button)return;
  const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
  const storageKey="phantom-support-motion-paused";
  let paused=false, visible=typeof IntersectionObserver!=="function";
  try{paused=sessionStorage.getItem(storageKey)==="true";}catch(error){}
  const sync=()=>{
    hero.toggleAttribute("data-motion-active",visible&&!document.hidden&&!paused&&!reduced.matches);
    hero.toggleAttribute("data-motion-ready",!reduced.matches);
    button.hidden=reduced.matches;
    button.setAttribute("aria-pressed",String(paused));
    button.title=paused?"Возобновить анимацию фона":"Приостановить анимацию фона";
  };
  button.addEventListener("click",()=>{
    paused=!paused;
    try{sessionStorage.setItem(storageKey,String(paused));}catch(error){}
    sync();
  });
  if(typeof IntersectionObserver==="function"){
    const observer=new IntersectionObserver(entries=>{
      visible=entries.some(entry=>entry.isIntersecting&&entry.intersectionRatio>=.05);
      sync();
    },{threshold:[0,.05]});
    observer.observe(hero);
  }
  document.addEventListener("visibilitychange",sync);
  if(reduced.addEventListener)reduced.addEventListener("change",sync);
  else if(reduced.addListener)reduced.addListener(sync);
  sync();
})();
