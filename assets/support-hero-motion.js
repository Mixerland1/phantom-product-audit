/* Support hub decorative motion. Static scene without JS; respect motion preference and pause off screen. */
(()=>{
  "use strict";
  const hero=document.querySelector(".support-hub > .support-hero");
  const button=hero?.querySelector(".support-motion-toggle");
  if(!hero)return;
  // Reuse the six original rings; give the remaining junctions a wave as well.
  // Random period and negative phase keep the scene asynchronous from the first frame.
  const nodes=hero.querySelector(".support-motion-nodes");
  if(nodes){
    const circles=[...nodes.querySelectorAll("circle:not(.ring)")];
    const rings=[...nodes.querySelectorAll("circle.ring")];
    const byPosition=new Map(rings.map(r=>[r.getAttribute("cx")+","+r.getAttribute("cy"),r]));
    for(const dot of circles){
      const x=dot.getAttribute("cx"),y=dot.getAttribute("cy");
      let ring=byPosition.get(x+","+y);
      if(!ring){
        ring=document.createElementNS("http://www.w3.org/2000/svg","circle");
        ring.setAttribute("class","ring");
        ring.setAttribute("cx",x);ring.setAttribute("cy",y);
        ring.setAttribute("r","6");
        ring.setAttribute("data-generated","");
        nodes.insertBefore(ring,dot);
      }
      const period=5.5+Math.random()*5;
      ring.style.setProperty("--ripple-period",period.toFixed(3)+"s");
      ring.style.setProperty("--ripple-phase",(-Math.random()*period).toFixed(3)+"s");
      ring.classList.add("support-node-ripple");
    }
  }
  const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
  const storageKey="phantom-support-motion-paused";
  let paused=false, visible=typeof IntersectionObserver!=="function";
  // The support hub retains its explicit control; documentation has no button.
  if(button){try{paused=sessionStorage.getItem(storageKey)==="true";}catch(error){}}
  const sync=()=>{
    hero.toggleAttribute("data-motion-active",visible&&!document.hidden&&!paused&&!reduced.matches);
    hero.toggleAttribute("data-motion-ready",!reduced.matches);
    if(button){
      button.hidden=reduced.matches;
      button.setAttribute("aria-pressed",String(paused));
      button.title=paused?"Возобновить анимацию фона":"Приостановить анимацию фона";
    }
  };
  button?.addEventListener("click",()=>{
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
