/* Reuse the support hub's session pause preference. */
(()=>{"use strict";
const hero=document.querySelector("main > .support-art-hero"),button=hero?.querySelector(".support-art-toggle");if(!hero||!button)return;
const reduced=matchMedia("(prefers-reduced-motion: reduce)"),key="phantom-support-motion-paused";
let paused=false,visible=typeof IntersectionObserver!=="function";
try{paused=sessionStorage.getItem(key)==="true"}catch(error){}
// Fixed certificate vertices have independent randomized periods, phase and peak brightness.
for(const node of hero.querySelectorAll(".support-art-node")){
 const period=5.5+Math.random()*7;
 node.style.setProperty("--node-period",period.toFixed(2)+"s");
 node.style.setProperty("--node-delay",(-Math.random()*period).toFixed(2)+"s");
 node.style.setProperty("--node-peak",(0.48+Math.random()*.38).toFixed(2));
}
const sync=()=>{hero.toggleAttribute("data-art-active",visible&&!document.hidden&&!paused&&!reduced.matches);hero.toggleAttribute("data-art-ready",!reduced.matches);button.hidden=reduced.matches;button.setAttribute("aria-pressed",String(paused));button.title=paused?"Возобновить анимацию фона":"Приостановить анимацию фона"};
button.addEventListener("click",()=>{paused=!paused;try{sessionStorage.setItem(key,String(paused))}catch(error){}sync()});
if(typeof IntersectionObserver==="function"){const observer=new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting&&e.intersectionRatio>=.05);sync()},{threshold:[0,.05]});observer.observe(hero)}
document.addEventListener("visibilitychange",sync);if(reduced.addEventListener)reduced.addEventListener("change",sync);else if(reduced.addListener)reduced.addListener(sync);sync();
})();