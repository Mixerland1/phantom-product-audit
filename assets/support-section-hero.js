/* Reuse the support hub's session pause preference. Certificates pulse only at fixed mesh intersections. */
(()=>{"use strict";
const hero=document.querySelector("main > .support-art-hero"),button=hero?.querySelector(".support-art-toggle");if(!hero||!button)return;
const reduced=matchMedia("(prefers-reduced-motion: reduce)"),key="phantom-support-motion-paused";
let paused=false,visible=typeof IntersectionObserver!=="function",active=false;
try{paused=sessionStorage.getItem(key)==="true"}catch(error){}
const nodes=[...hero.querySelectorAll(".support-art-node")],nodeAnimations=new Map();
const nextNodeCycle=(node,initial=false)=>{
 const previous=nodeAnimations.get(node);if(previous)previous.cancel();
 const duration=5600+Math.random()*4800,peak=.48+Math.random()*.35;
 const animation=node.animate([{opacity:0,offset:0},{opacity:peak,offset:.44},{opacity:0,offset:.87},{opacity:0,offset:1}],{duration,delay:initial?-Math.random()*duration:600+Math.random()*3600,easing:"ease-in-out",fill:"both"});
 nodeAnimations.set(node,animation);
 animation.onfinish=()=>{if(nodeAnimations.get(node)===animation)nextNodeCycle(node)};
 if(!active)animation.pause();
};
if(nodes.length&&typeof nodes[0].animate==="function"){
 hero.setAttribute("data-art-node-waapi","");
 nodes.forEach(node=>nextNodeCycle(node,true));
}
const sync=()=>{
 active=visible&&!document.hidden&&!paused&&!reduced.matches;
 hero.toggleAttribute("data-art-active",active);
 hero.toggleAttribute("data-art-ready",!reduced.matches);
 button.hidden=reduced.matches;
 button.setAttribute("aria-pressed",String(paused));
 button.title=paused?"Возобновить анимацию фона":"Приостановить анимацию фона";
 nodeAnimations.forEach(animation=>{if(active&&animation.playState==="paused")animation.play();else if(!active&&animation.playState==="running")animation.pause()});
};
button.addEventListener("click",()=>{paused=!paused;try{sessionStorage.setItem(key,String(paused))}catch(error){}sync()});
if(typeof IntersectionObserver==="function"){const observer=new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting&&e.intersectionRatio>=.05);sync()},{threshold:[0,.05]});observer.observe(hero)}
document.addEventListener("visibilitychange",sync);if(reduced.addEventListener)reduced.addEventListener("change",sync);else if(reduced.addListener)reduced.addListener(sync);sync();
})();
