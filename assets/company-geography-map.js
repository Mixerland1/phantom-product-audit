/* Interactive Russian-language overview; local Natural Earth basemap. */
(()=>{"use strict";
const root=document.getElementById("company-geography-map"),data=window.MDIS_COMPANY_GEOGRAPHY;if(!root||!data)return;
const coordinates=[[55.7494733,37.3523255],[44.4858889,39.167737],[59.9342802,30.3350986],[51.5563789,45.9798167],[46.9641127,142.7347556],[56.0152834,92.8932476],[55.8304307,49.0660806],[40.065216,43.919732],[53.6960092,25.7356085],[8.1689788,77.710136],[22.251977,114.1482833],[28.8297793,50.8837795],[45.0392674,38.987221],[56.8389261,60.6057025],[56.0152834,92.8932476],[52.2869741,104.3050183],[48.5027313,135.0662599],[55.1644419,61.4368431],[62.0354523,129.6754745],[61.0090919,69.0374596],[54.9884804,73.3242362],[56.8389261,60.6057025],[52.0515032,113.4711906]];
const canvas=root.querySelector(".company-map-canvas"),ctx=canvas.getContext("2d"),layer=root.querySelector(".company-map-pins"),fallback=root.querySelector(".company-map-fallback");if(!ctx)return;
const minZoom=.65,maxZoom=5.8,base=256,clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const project=([lat,lon])=>{const s=Math.sin(clamp(lat,-85,85)*Math.PI/180);return [(lon+180)/360,.5-Math.log((1+s)/(1-s))/(4*Math.PI)]};
const points=coordinates.map(project),pins=coordinates.map(([lat,lon])=>{const el=document.createElement("span");el.className="company-map-pin";el.dataset.latitude=String(lat);el.dataset.longitude=String(lon);layer.append(el);return el});
const countries=data.countries.map(c=>({...c,label:project(c.label),polygons:c.polygons.map(poly=>poly.map(ring=>ring.map(([lon,lat])=>project([lat,lon]))))})),cities=data.cities.map(c=>({...c,point:project(c.point)}));
let center=[.70,.35],zoom=3,active=false,touched=false,drag=null;
const world=()=>base*2**zoom;
function fit(){const w=root.clientWidth,h=root.clientHeight;if(!w||!h)return;const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);center=[(x0+x1)/2,(y0+y1)/2];zoom=clamp(Math.log2(Math.min(Math.max(100,w-90)/(x1-x0),Math.max(100,h-86)/(y1-y0))/base),minZoom,maxZoom);touched=false;draw()}
function draw(){if(!active)return;const w=root.clientWidth,h=root.clientHeight;if(!w||!h)return;const dpr=Math.min(devicePixelRatio||1,2),full=world(),left=center[0]*full-w/2,top=center[1]*full-h/2,screen=p=>[p[0]*full-left,p[1]*full-top];
canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle="#dcecf2";ctx.fillRect(0,0,w,h);
ctx.lineJoin="round";ctx.lineWidth=.65;ctx.strokeStyle="#b7c8c3";ctx.fillStyle="#f1f3ea";
for(const c of countries){for(const poly of c.polygons){ctx.beginPath();for(const ring of poly){ring.forEach((p,i)=>{const [x,y]=screen(p);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.closePath()}ctx.fill("evenodd");ctx.stroke()}}
const used=[];const label=(name,p,kind)=>{if(!name||!/[А-Яа-яЁё]/.test(name))return;const [x,y]=screen(p);ctx.font=kind==="country"?"600 12px Arial,sans-serif":"11px Arial,sans-serif";const tw=ctx.measureText(name).width,r=[x-tw/2-5,y-10,x+tw/2+5,y+7];if(r[0]<8||r[1]<8||r[2]>w-8||r[3]>h-23||used.some(q=>!(r[2]<q[0]||r[0]>q[2]||r[3]<q[1]||r[1]>q[3])))return;used.push(r);ctx.textAlign="center";ctx.textBaseline="middle";ctx.strokeStyle="#f7faf6";ctx.lineWidth=3;ctx.strokeText(name,x,y);ctx.fillStyle=kind==="country"?"#617872":"#314a56";ctx.fillText(name,x,y)};
for(const c of [...countries].sort((a,b)=>a.rank-b.rank)){if(c.rank<=3||zoom>=3.3)label(c.name,c.label,"country")}
if(zoom>=2.6){for(const c of [...cities].sort((a,b)=>a.rank-b.rank)){if(zoom>=3.6||c.rank<=1)label(c.name,c.point,"city")}}
points.forEach((p,i)=>{const [x,y]=screen(p);pins[i].style.left=x+"px";pins[i].style.top=y+"px";pins[i].hidden=x<0||y<0||x>w||y>h});
root.dataset.zoom=String(zoom);root.dataset.markerCount=String(pins.length);root.dataset.mapLanguage="ru";root.dataset.basemap="natural-earth";root.querySelector('[data-map-zoom="in"]').disabled=zoom>=maxZoom;root.querySelector('[data-map-zoom="out"]').disabled=zoom<=minZoom;fallback.hidden=true}
function changeZoom(delta){touched=true;zoom=clamp(zoom+delta,minZoom,maxZoom);draw()}
function pan(dx,dy){touched=true;center=[clamp(center[0]+dx/world(),0,1),clamp(center[1]+dy/world(),0,1)];draw()}
root.querySelectorAll("[data-map-zoom]").forEach(b=>b.addEventListener("click",()=>{const action=b.dataset.mapZoom;if(action==="fit")fit();else changeZoom(action==="in"?1:-1)}));
root.addEventListener("keydown",e=>{if(e.target!==root)return;const moves={ArrowLeft:[-80,0],ArrowRight:[80,0],ArrowUp:[0,-80],ArrowDown:[0,80]};if(moves[e.key]){e.preventDefault();pan(...moves[e.key])}else if(e.key==="+"||e.key==="="||e.key==="-"){e.preventDefault();changeZoom(e.key==="-"?-1:1)}else if(e.key==="Home"){e.preventDefault();fit()}});
root.addEventListener("pointerdown",e=>{if(e.pointerType==="touch"||e.button!==0||e.target.closest("button,a"))return;drag={id:e.pointerId,x:e.clientX,y:e.clientY};root.setPointerCapture?.(e.pointerId)});
root.addEventListener("pointermove",e=>{if(!drag||drag.id!==e.pointerId)return;pan(drag.x-e.clientX,drag.y-e.clientY);drag.x=e.clientX;drag.y=e.clientY});
for(const event of ["pointerup","pointercancel","lostpointercapture"])root.addEventListener(event,()=>{drag=null});
const start=()=>{if(active)return;active=true;fit();if(typeof ResizeObserver==="function")new ResizeObserver(()=>touched?draw():fit()).observe(root);else window.addEventListener("resize",()=>touched?draw():fit())};
if(typeof IntersectionObserver==="function"){const observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){observer.disconnect();start()}},{rootMargin:"300px"});observer.observe(root)}else start();
})();
