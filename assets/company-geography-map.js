/* Geography of MDis projects: exact source coordinates from mdis.ru/about/; OSM tiles as used by Contacts. No geocoding or invented markers. */
(()=>{"use strict";
const root=document.getElementById("company-geography-map");if(!root)return;
const coordinates=[[55.7494733,37.3523255],[44.4858889,39.167737],[59.9342802,30.3350986],[51.5563789,45.9798167],[46.9641127,142.7347556],[56.0152834,92.8932476],[55.8304307,49.0660806],[40.065216,43.919732],[53.6960092,25.7356085],[8.1689788,77.710136],[22.251977,114.1482833],[28.8297793,50.8837795],[45.0392674,38.987221],[56.8389261,60.6057025],[56.0152834,92.8932476],[52.2869741,104.3050183],[48.5027313,135.0662599],[55.1644419,61.4368431],[62.0354523,129.6754745],[61.0090919,69.0374596],[54.9884804,73.3242362],[56.8389261,60.6057025],[52.0515032,113.4711906]];
const tileLayer=root.querySelector(".company-map-tiles"),pinLayer=root.querySelector(".company-map-pins"),fallback=root.querySelector(".company-map-fallback");
const tileSize=256,minZoom=1,maxZoom=10,tiles=new Map();
const pins=coordinates.map(([lat,lon])=>{const img=document.createElement("img");img.src="assets/company-geography-pin.svg";img.alt="";img.draggable=false;img.dataset.latitude=String(lat);img.dataset.longitude=String(lon);pinLayer.append(img);return img});
const project=([lat,lon])=>{const s=Math.sin(Math.max(-85,Math.min(85,lat))*Math.PI/180);return [(lon+180)/360,.5-Math.log((1+s)/(1-s))/(4*Math.PI)]};
const points=coordinates.map(project);let center=[.70,.35],zoom=3,active=false,touched=false,drag=null;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const world=()=>tileSize*2**zoom;
const fit=()=>{const w=root.clientWidth,h=root.clientHeight;if(!w||!h)return;const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);center=[(x0+x1)/2,(y0+y1)/2];zoom=clamp(Math.log2(Math.min(Math.max(100,w-100)/(x1-x0),Math.max(100,h-86)/(y1-y0))/tileSize),minZoom,maxZoom);touched=false;draw()};
function check(){const visible=[...tiles.values()];fallback.hidden=visible.some(img=>img.complete&&img.naturalWidth>0)}
function draw(){if(!active)return;const w=root.clientWidth,h=root.clientHeight;if(!w||!h)return;const level=Math.floor(zoom),scale=2**(zoom-level),extent=2**level,size=tileSize*scale,full=world(),left=center[0]*full-w/2,top=center[1]*full-h/2,visible=new Set();
for(let y=Math.floor(top/size);y<=Math.floor((top+h)/size);y++){if(y<0||y>=extent)continue;for(let x=Math.floor(left/size);x<=Math.floor((left+w)/size);x++){const wrap=((x%extent)+extent)%extent,key=level+"/"+x+"/"+y;visible.add(key);let img=tiles.get(key);if(!img){img=document.createElement("img");img.alt="";img.draggable=false;img.decoding="async";img.referrerPolicy="strict-origin-when-cross-origin";img.addEventListener("load",check);img.addEventListener("error",check);tiles.set(key,img);tileLayer.append(img);img.src="https://tile.openstreetmap.org/"+level+"/"+wrap+"/"+y+".png"}img.style.left=(x*size-left)+"px";img.style.top=(y*size-top)+"px";img.style.width=size+"px";img.style.height=size+"px"}}
for(const [key,img] of tiles)if(!visible.has(key)){img.remove();tiles.delete(key)}
points.forEach((p,i)=>{const x=p[0]*full-left,y=p[1]*full-top;pins[i].style.left=x+"px";pins[i].style.top=y+"px"});
root.dataset.zoom=String(zoom);root.dataset.markerCount=String(pins.length);root.querySelector('[data-map-zoom="in"]').disabled=zoom>=maxZoom;root.querySelector('[data-map-zoom="out"]').disabled=zoom<=minZoom;check()}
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
