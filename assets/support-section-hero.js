/* Reuse the support hub's session pause preference. Certificates pulse only at fixed mesh intersections. */
(()=>{"use strict";
const hero=document.querySelector("main > .support-art-hero"),button=hero?.querySelector(".support-art-toggle");if(!hero||!button)return;
const reduced=matchMedia("(prefers-reduced-motion: reduce)"),key="phantom-support-motion-paused";
let paused=false,visible=typeof IntersectionObserver!=="function",active=false;
try{paused=sessionStorage.getItem(key)==="true"}catch(error){}
const nodes=[...hero.querySelectorAll(".support-art-node")],nodeAnimations=new Map(),pulseAnimations=new Map();
// The invisible raster-traced polylines remain the only route source.
// Sample densely enough to follow every bend, with additional exact vertices.
for(const route of hero.querySelectorAll(".support-art-route")){
 const length=route.getTotalLength();if(!(length>0))continue;
 const style=route.style,duration=parseFloat(style.getPropertyValue("--pulse-duration"))*1000;
 const delay=parseFloat(style.getPropertyValue("--pulse-delay"))*1000;
 const point=document.createElementNS("http://www.w3.org/2000/svg","circle");
 point.setAttribute("class","support-art-pulse"+(route.classList.contains("accent")?" accent":""));
 point.setAttribute("cx","0");point.setAttribute("cy","0");point.setAttribute("r","2.7");
 route.after(point);
 if(typeof point.animate!=="function")continue;
 const distances=new Set([0,length,length*.08,length*.92]);
 const segments=Math.ceil(length/2);
 for(let i=1;i<segments;i++)distances.add(length*i/segments);
 // Existing routes are M/L polylines. Include their exact corner distances.
 const vertices=route.getAttribute("d").match(/[ML]\s*-?\d+(?:\.\d+)?\s+-?\d+(?:\.\d+)?/g)||[];
 let prev=null,travel=0;
 for(const vertex of vertices){
  const [x,y]=vertex.slice(1).trim().split(/\s+/).map(Number);
  if(prev)travel+=Math.hypot(x-prev[0],y-prev[1]);
  prev=[x,y];if(travel>0&&travel<length-.001)distances.add(travel);
 }
 const frames=[...distances].sort((a,b)=>a-b).map(d=>{
  const p=route.getPointAtLength(d),offset=d/length;
  return {offset,transform:"translate("+p.x+"px,"+p.y+"px)",opacity:Math.min(1,offset/.08,(1-offset)/.08)};
 });
 const animation=point.animate(frames,{duration,iterations:Infinity,direction:route.classList.contains("reverse")?"alternate-reverse":"alternate",easing:"linear",fill:"both"});
 animation.pause();animation.currentTime=Math.max(0,-delay);
 pulseAnimations.set(point,animation);
}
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
 for(const animations of [nodeAnimations,pulseAnimations])animations.forEach(animation=>{if(active&&animation.playState==="paused")animation.play();else if(!active&&animation.playState==="running")animation.pause()});
};
button.addEventListener("click",()=>{paused=!paused;try{sessionStorage.setItem(key,String(paused))}catch(error){}sync()});
if(typeof IntersectionObserver==="function"){const observer=new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting&&e.intersectionRatio>=.05);sync()},{threshold:[0,.05]});observer.observe(hero)}
document.addEventListener("visibilitychange",sync);if(reduced.addEventListener)reduced.addEventListener("change",sync);else if(reduced.addListener)reduced.addListener(sync);sync();
})();
