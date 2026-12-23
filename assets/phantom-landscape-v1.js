"use strict";
function waveNodes(points,kind){
 const vertical=kind==="documentation",period=vertical?15:12,travel=vertical?10:8.5;
 const chosen=[];
 for(let j=0;j<points.length;j++)for(let i=0;i<points[j].length;i++){
  const [x,y]=points[j][i];
  if(x<0||x>1600||y<0||y>650||(i+2*j)%3!==0)continue;
  chosen.push({x,y,r:(i+j)%5===0?2.45:1.75});
 }
 const axis=p=>vertical?-p.y:p.x;
 const lo=Math.min(...chosen.map(axis)),hi=Math.max(...chosen.map(axis));
 return chosen.map(p=>{
  const arrival=(axis(p)-lo)/Math.max(1,hi-lo)*travel;
  // Negative delay preserves a running periodic wave without a startup blank.
  const delay=(arrival-period).toFixed(3);
  return `<circle class="terrain-node terrain-wave-node" cx="${p.x}" cy="${p.y}" r="${p.r}" data-wave-arrival="${arrival.toFixed(3)}" style="--node-delay:${delay}s"/>`;
 }).join("");
}
function scene(kind){
 const product=kind==="products",n=39,m=15,points=[];
 for(let j=0;j<m;j++){let row=[];for(let i=0;i<n;i++){let u=i/(n-1),v=j/(m-1),x=-110+u*1830+(j%2?16:0)+(v-.5)*95;
 let crest=product?-255*Math.exp(-Math.pow((u-.83)/.18,2))+75*Math.exp(-Math.pow((u-.29)/.22,2)):-150*Math.exp(-Math.pow((u-.24)/.20,2))-105*Math.exp(-Math.pow((u-.77)/.22,2));
 let y=(product?375:410)+v*310+crest*(1-.38*v)+Math.sin(u*11+v*2.7)*(product?29:19)-Math.sin(v*4+u*6)*19;
 row.push([Math.round(x),Math.round(y)]);}points.push(row);}
 const p=(j,i)=>points[j][i].join(" ");
 let facets="",lines="",nodes="";
 for(let j=0;j<m-1;j++)for(let i=0;i<n-1;i++){let o=(.025+((i*13+j*7)%11)*.011).toFixed(3);facets+=`<path class="terrain-facet" opacity="${o}" d="M${p(j,i)}L${p(j,i+1)}L${p(j+1,i+1)}Z"/>`;lines+=`M${p(j,i)}L${p(j+1,i)}L${p(j+1,i+1)}L${p(j,i)}`;}
 for(let j=0;j<m;j++){lines+=`M${points[j].map(x=>x.join(" ")).join("L")}`;}
 nodes=waveNodes(points,"products");
 let routes=product?["M-70 510C220 510 290 410 540 410S770 452 910 338 1130 175 1300 175 1500 94 1660 40","M-30 580C360 580 460 475 720 470S970 440 1110 302 1430 290 1650 160","M300 670C630 585 680 390 890 365S1100 90 1250 90 1500 35 1650 -30","M720 -30C850 95 900 190 1050 205S1290 310 1650 310"]:["M-50 150C230 150 245 370 510 375S750 235 945 235 1300 380 1650 130","M-50 460C180 460 290 290 545 290S740 475 1020 475 1250 240 1650 250","M100 680C380 530 560 590 760 490S1040 355 1220 390 1420 510 1650 440","M720 -50C790 120 1040 100 1135 200S1340 340 1650 350"];
 for(let j of [2,6,10,13])routes.push("M"+points[j].map(x=>x.join(" ")).join("L"));
 let track=routes.map((d,i)=>{
  const accent=i===2?' red':'',duration=((13+i*2)*1.4).toFixed(1),phase=-(i*3.1*1.4);
  return '<path class="land-track'+accent+'" d="'+d+'" pathLength="1000"/>'+
   '<g class="land-signal product-route-signal'+accent+'">'+
   '<g class="product-route-streak"><path class="doc-streak-halo" d="M-7 0H7"/><path class="doc-streak-core" d="M-5 0H5"/>'+
   '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.04;.96;1" dur="'+duration+'s" begin="'+phase+'s" repeatCount="indefinite"/></g>'+
   '<animateMotion path="'+d+'" calcMode="paced" rotate="auto" dur="'+duration+'s" begin="'+phase+'s" repeatCount="indefinite"/></g>';
 }).join("");
 return `<svg viewBox="0 0 1600 650" preserveAspectRatio="none" aria-hidden="true" focusable="false"><defs><linearGradient id="${kind}-sky" x1="0" x2="1" y1="0" y2=".75"><stop stop-color="var(--land-sky)"/><stop offset=".48" stop-color="var(--land-mid)"/><stop offset="1" stop-color="var(--land-deep)"/></linearGradient><linearGradient id="${kind}-ridge" x1="0" y1="0" x2=".95" y2="1"><stop stop-color="var(--land-ridge)" stop-opacity=".18"/><stop offset=".55" stop-color="var(--land-ridge)" stop-opacity=".55"/><stop offset="1" stop-color="var(--land-deep)" stop-opacity=".82"/></linearGradient></defs><rect width="1600" height="650" fill="url(#${kind}-sky)"/><path d="${product?"M0 450Q340 500 690 390T1300 140L1600 20V650H0Z":"M0 350Q280 170 520 350T990 380 1600 140V650H0Z"}" fill="url(#${kind}-ridge)"/><path d="${product?"M0 590Q280 440 570 535T1120 420 1600 195V650H0Z":"M0 510Q220 350 470 440T920 540 1600 285V650H0Z"}" fill="var(--land-deep)" opacity=".16"/><g>${facets}<path class="terrain-wire" d="${lines}"/>${nodes}</g>${track}</svg>`;
}
function documentationScene(){
 const n=28,m=19,points=[];
 for(let j=0;j<m;j++){const v=j/(m-1),row=[];for(let i=0;i<n;i++){const u=i/(n-1),angle=-1.42+u*2.85,rad=120+v*420;const x=1180+Math.cos(angle)*rad-390+Math.sin(v*3.2)*90-140*u;const y=310+Math.sin(angle)*rad*.69+v*65-70*Math.sin(u*5.7);row.push([Math.round(x),Math.round(y)]);}points.push(row);}
 const p=(j,i)=>points[j][i].join(" ");let wires="",facets="",nodes="";
 for(let j=0;j<m-1;j++)for(let i=0;i<n-1;i++){wires+="M"+p(j,i)+"L"+p(j+1,i)+"L"+p(j+1,i+1)+"L"+p(j,i);if((i+j)%3===0)facets+='<path class="terrain-facet" opacity=".14" d="M'+p(j,i)+'L'+p(j,i+1)+'L'+p(j+1,i+1)+'Z"/>';}
 for(let j=0;j<m;j++){wires+="M"+points[j].map(x=>x.join(" ")).join("L");}
 nodes=waveNodes(points,"documentation");
 const routes=["M-40 90 C260 90 340 190 550 190 S950 70 1220 70 S1470 120 1650 120","M-50 600 C210 600 360 420 590 420 S1000 570 1240 570 S1500 420 1660 420","M-40 475 C290 475 380 280 610 280 S950 390 1210 390 S1480 265 1650 265","M450 -40 C480 110 660 190 710 340 S900 620 1200 670"];
 for(const j of [2,6,11,16])routes.push("M"+points[j].map(x=>x.join(" ")).join("L"));
 const track=routes.map((d,i)=>{
  const accent=i===2?' red':'',duration=((14+i*2)*1.4).toFixed(1),phase=-(i*2.8*1.4);
  // Move a small vector marker continuously along the original path, instead
  // of repainting a filtered dash at each animation tick. Pace by arc length.
  return '<path class="land-track'+accent+'" d="'+d+'" pathLength="1000"/>'+
   '<g class="land-signal doc-route-signal'+accent+'">'+
   '<g class="doc-route-streak"><path class="doc-streak-halo" d="M-5 0H5"/><path class="doc-streak-core" d="M-4 0H4"/>'+
   '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.04;.96;1" dur="'+duration+'s" begin="'+phase+'s" repeatCount="indefinite"/></g>'+
   '<animateMotion path="'+d+'" calcMode="paced" rotate="auto" dur="'+duration+'s" begin="'+phase+'s" repeatCount="indefinite"/></g>';
 }).join("");
 return '<svg viewBox="0 0 1600 650" preserveAspectRatio="none" aria-hidden="true" focusable="false"><defs><linearGradient id="documentation-sky" x1="0" y1="0" x2="1" y2="1"><stop stop-color="var(--land-sky)"/><stop offset=".62" stop-color="var(--land-mid)"/><stop offset="1" stop-color="var(--land-deep)"/></linearGradient><linearGradient id="documentation-sheet" x1="0" y1="0" x2="1" y2="1"><stop stop-color="var(--land-facet)" stop-opacity=".85"/><stop offset="1" stop-color="var(--land-ridge)" stop-opacity=".15"/></linearGradient></defs><rect width="1600" height="650" fill="url(#documentation-sky)"/><path d="M0 75Q300 -45 625 135T1600 52V170Q1200 330 850 190T0 210Z" fill="url(#documentation-sheet)"/><path d="M0 480Q410 225 740 395T1600 330V650H0Z" fill="var(--land-deep)" opacity=".15"/><path d="M0 530Q380 365 750 500T1600 390V470Q1160 685 790 575T0 610Z" fill="url(#documentation-sheet)"/><g>'+facets+'<path class="terrain-wire" d="'+wires+'"/>'+nodes+'</g>'+track+'</svg>';
}

(function init(){
 const layers=[...document.querySelectorAll(".phantom-landscape[data-landscape]")];for(const el of layers)el.innerHTML=el.dataset.landscape==='documentation'?documentationScene():scene('products');
 const NS="http://www.w3.org/2000/svg",grids=[...document.querySelectorAll(".catalog-software,.catalog-specialized")];
 for(const grid of grids){
  const complex=grid.classList.contains("catalog-specialized"),svg=document.createElementNS(NS,"svg");
  svg.setAttribute("class","card-circuit "+(complex?"complex-circuit":"software-circuit"));svg.setAttribute("aria-hidden","true");svg.setAttribute("focusable","false");grid.prepend(svg);
  let last="";
  function draw(){
   const b=svg.getBoundingClientRect(),cards=[...grid.querySelectorAll(":scope > .small-card")];if(!b.width||!b.height||cards.length!==(complex?4:3))return;
   const r=cards.map(c=>{const x=c.getBoundingClientRect();return {x:x.left-b.left,y:x.top-b.top,w:x.width,h:x.height,cx:x.left-b.left+x.width/2,cy:x.top-b.top+x.height/2}});
   const key=JSON.stringify([b.width,b.height,r]);if(key===last)return;last=key;svg.setAttribute("viewBox","0 0 "+b.width+" "+b.height);
   const a=r[0],c=r[1],d=r[2],e=r[3],L=Math.max(2,a.x-25),R=Math.min(b.width-2,Math.max(...r.map(x=>x.x+x.w))+25);
   let paths=[];
   function link(u,v,side){const p=side+(side===L?12:-12);return complex?"M"+u.cx+" "+u.cy+" C"+side+" "+u.cy+" "+side+" "+u.cy+" "+side+" "+(u.cy+28)+" C"+side+" "+((u.cy+v.cy)/2)+" "+side+" "+(v.cy-28)+" "+side+" "+(v.cy-28)+" S"+side+" "+v.cy+" "+v.cx+" "+v.cy:"M"+u.cx+" "+u.cy+" H"+p+" Q"+side+" "+u.cy+" "+side+" "+(u.cy+12)+" V"+(v.cy-12)+" Q"+side+" "+v.cy+" "+p+" "+v.cy+" H"+v.cx;}
   function horizontal(u,v){const mid=(u.x+u.w+v.x)/2;return complex?"M"+u.cx+" "+u.cy+" C"+mid+" "+(u.cy-65)+" "+mid+" "+(v.cy+65)+" "+v.cx+" "+v.cy:"M"+u.cx+" "+(u.cy-20)+" H"+(mid-12)+" Q"+mid+" "+(u.cy-20)+" "+mid+" "+(u.cy-8)+" V"+(v.cy+8)+" Q"+mid+" "+(v.cy+20)+" "+(mid+12)+" "+(v.cy+20)+" H"+v.cx;}
   if(!complex){for(let i=0;i<2;i++)paths.push(Math.abs(r[i].y-r[i+1].y)<10?horizontal(r[i],r[i+1]):link(r[i],r[i+1],i%2?R:L));}
   else if(Math.abs(a.y-c.y)<10){const my=(a.y+a.h+d.y)/2;paths=[horizontal(a,c),horizontal(d,e),link(a,d,L),link(c,e,R),"M"+a.cx+" "+a.cy+" V"+(my-12)+" Q"+a.cx+" "+my+" "+(a.cx+12)+" "+my+" H"+(e.cx-12)+" Q"+e.cx+" "+my+" "+e.cx+" "+(my+12)+" V"+e.cy];if(complex)paths[4]="M"+c.cx+" "+c.cy+" C"+c.cx+" "+(my+45)+" "+d.cx+" "+(my-45)+" "+d.cx+" "+d.cy;}
   else for(let i=0;i<3;i++)paths.push(link(r[i],r[i+1],i%2?R:L));
   svg.innerHTML=paths.map((d,i)=>'<path class="card-track" d="'+d+'" pathLength="1000"/><path class="card-signal" d="'+d+'" pathLength="1000" style="--speed:'+(10+i*2)+'s;--phase:-'+(i*2.7)+'s"/>').join("");
  }
  if(typeof ResizeObserver==="function"){const observer=new ResizeObserver(draw);observer.observe(grid);for(const card of grid.querySelectorAll(":scope > .small-card"))observer.observe(card);}else window.addEventListener("resize",draw);draw();
 }
 const targets=[...layers,...grids],visible=new Set(),reduced=matchMedia("(prefers-reduced-motion: reduce)");
 function sync(){for(const el of targets){
 const active=visible.has(el)&&!document.hidden&&!reduced.matches;
 el.toggleAttribute("data-landscape-active",active);
 if(el.dataset.landscape==="documentation"||el.dataset.landscape==="products"){
  const svg=el.querySelector("svg");
  if(svg&&typeof svg.pauseAnimations==="function"&&typeof svg.unpauseAnimations==="function"){
   if(active){if(svg.animationsPaused())svg.unpauseAnimations();}
   else if(!svg.animationsPaused())svg.pauseAnimations();
  }
 }
}}
 if(typeof IntersectionObserver==="function"){const observer=new IntersectionObserver(entries=>{for(const entry of entries)entry.isIntersecting?visible.add(entry.target):visible.delete(entry.target);sync()},{threshold:0});for(const el of targets)observer.observe(el);}else targets.forEach(el=>visible.add(el));
 document.addEventListener("visibilitychange",sync);reduced.addEventListener?reduced.addEventListener("change",sync):reduced.addListener(sync);sync();
})();
