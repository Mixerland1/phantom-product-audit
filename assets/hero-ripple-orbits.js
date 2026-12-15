/* Four expanding concentric ripples. One marker per ring, exactly on its circumference.
   Board markers are dots; home server markers are short circular arcs. Background routes
   supply the displayed speed. Existing hero visibility/reduced-motion gates are retained. */
(()=>{"use strict";
const TAU=Math.PI*2,BASE_CYCLE=24000;
const opacity=p=>p<.15?p/.15*.85:p<.55?.85-(p-.15)/.4*.20:p<.85?.65-(p-.55)/.3*.49:Math.max(0,.16*(1-p)/.15);
const reduced=matchMedia("(prefers-reduced-motion: reduce)");
for(const svg of document.querySelectorAll("svg[data-ripple-orbits]")){
 const hero=svg.closest(".hero"),type=svg.dataset.rippleOrbits,activity=svg.dataset.rippleActivity;
 if(!hero)continue;
 const requestedRate=Number(svg.dataset.rippleRate),rate=requestedRate>0&&requestedRate<=1?requestedRate:1,CYCLE=BASE_CYCLE/rate;
 svg.dataset.rippleCycleMs=String(CYCLE);
 const groups=[...svg.querySelectorAll(".ripple-orbit")].map((group,i)=>({ring:group.querySelector(".ripple-ring"),marker:group.querySelector(".ripple-marker"),phase:i*CYCLE/4,theta:[-.95,2.1,3.8,5.4][i]}));
 if(groups.length!==4||groups.some(g=>!g.ring||!g.marker))continue;
 let frame=0,last=0,elapsed=0,geometry=null,speed=40*rate;
 const set=(el,key,value)=>el.setAttribute(key,Number(value).toFixed(3));
 const measure=()=>{
  const rect=svg.getBoundingClientRect();if(!(rect.width>0&&rect.height>0))return false;
  if(type==="streak")svg.setAttribute("viewBox","0 0 "+rect.width+" "+rect.height);
  const vb=svg.viewBox.baseVal,m=svg.getScreenCTM();
  if(!(vb.width>0&&vb.height>0&&m))return false;
  const scale=Math.hypot(m.a,m.b);if(!(scale>0))return false;
  geometry={cx:vb.x+vb.width/2,cy:vb.y+vb.height/2,scale,maxR:type==="dot"?290:vb.width*.90};
  // Measure the actual background animation's displayed linear speed, not an angular guess.
  const routes=Array.from(hero.querySelectorAll(type==="dot"?".support-art-route":".hero-motion-pulse"));
  const speeds=routes.map(route=>{
   const matrix=route.getScreenCTM();if(!matrix)return 0;
   const duration=type==="dot"?parseFloat(route.style.getPropertyValue("--pulse-duration")):parseFloat(getComputedStyle(route).animationDuration);
   if(!(duration>0))return 0;
   const len=route.getTotalLength(),samples=64;
   let total=0,prev=route.getPointAtLength(0);
   for(let i=1;i<=samples;i++){
    const p=route.getPointAtLength(len*i/samples),dx=p.x-prev.x,dy=p.y-prev.y;
    total+=Math.hypot(matrix.a*dx+matrix.c*dy,matrix.b*dx+matrix.d*dy);prev=p;
   }
   return total/duration;
  }).filter(v=>Number.isFinite(v)&&v>0).sort((a,b)=>a-b);
  if(speeds.length)speed=speeds[Math.floor(speeds.length/2)]*rate;
  svg.dataset.rippleSpeed=speed.toFixed(2);return true;
 };
 const paint=(dt=0,still=false)=>{
  if(!geometry)return;
  const {cx,cy,scale,maxR}=geometry;
  groups.forEach((g,i)=>{
   const p=still?[.2,.4,.6,.8][i]:((elapsed+g.phase)%CYCLE)/CYCLE;
   const radius=maxR*((type==="dot"?.06:.08)+(type==="dot"?.94:.92)*p);
   if(dt>0)g.theta=(g.theta+speed*dt/1000/Math.max(radius*scale,1))%TAU;
   const alpha=still?.38:opacity(p)*(type==="dot"?.66:1);
   set(g.ring,"cx",cx);set(g.ring,"cy",cy);set(g.ring,"r",radius);
   g.ring.style.opacity=String(alpha);
   g.marker.style.opacity=still?"0":String(Math.min(1,alpha*1.6));
   if(type==="dot"){
    set(g.marker,"cx",cx+radius*Math.cos(g.theta));
    set(g.marker,"cy",cy+radius*Math.sin(g.theta));
    set(g.marker,"r",2.4/scale);
   }else{
    // Exact circular arc, fixed 13 CSS-pixel length, tangent to the moving ring.
    const half=Math.min(.48,6.5/scale/radius),a=g.theta-half,b=g.theta+half;
    const x1=cx+radius*Math.cos(a),y1=cy+radius*Math.sin(a),x2=cx+radius*Math.cos(b),y2=cy+radius*Math.sin(b);
    g.marker.setAttribute("d","M"+x1.toFixed(3)+" "+y1.toFixed(3)+" A"+radius.toFixed(3)+" "+radius.toFixed(3)+" 0 0 1 "+x2.toFixed(3)+" "+y2.toFixed(3));
   }
  });
  svg.setAttribute("data-ripple-ready","");
 };
 const active=()=>hero.hasAttribute(activity)&&!document.hidden&&!reduced.matches;
 const stop=()=>{if(frame)cancelAnimationFrame(frame);frame=0;last=0;};
 const tick=now=>{
  frame=0;if(!active()){last=0;return;}
  if(!last||now-last>=32){
   const dt=last?Math.min(now-last,100):0;last=now;
   elapsed=(elapsed+dt)%CYCLE;paint(dt);
  }
  frame=requestAnimationFrame(tick);
 };
 const sync=()=>{
  if(!geometry&&!measure())return;
  if(reduced.matches){stop();paint(0,true);return;}
  paint();if(active()){if(!frame)frame=requestAnimationFrame(tick);}else stop();
 };
 const resize=()=>{if(measure())paint(0,reduced.matches);sync();};
 new MutationObserver(sync).observe(hero,{attributes:true,attributeFilter:[activity]});
 if(typeof ResizeObserver==="function")new ResizeObserver(resize).observe(svg);else window.addEventListener("resize",resize,{passive:true});
 document.addEventListener("visibilitychange",sync);if(reduced.addEventListener)reduced.addEventListener("change",sync);else if(reduced.addListener)reduced.addListener(sync);
 resize();
}
})();
