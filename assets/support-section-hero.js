/* Shared decorative motion. Corporate pages reuse the certificate artwork; reduced motion and offscreen suspension are automatic. */
(()=>{"use strict";
const hero=document.querySelector("main > .support-art-hero");if(!hero)return;
const layer=hero.querySelector(".support-art-motion");
if(hero.dataset.art==="certificates"&&layer&&!layer.querySelector("svg"))layer.innerHTML="<svg viewBox=\"0 0 1671 941\" preserveAspectRatio=\"xMidYMid slice\" focusable=\"false\" aria-hidden=\"true\"><g transform=\"scale(1.0145719489981786 1.0140086206896552)\"><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"23\" cy=\"547\" r=\"2.8\" style=\"--node-duration:6.70s;--node-delay:-0.00s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"65\" cy=\"556\" r=\"2.1\" style=\"--node-duration:8.43s;--node-delay:-2.39s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"43\" cy=\"563\" r=\"2.1\" style=\"--node-duration:10.16s;--node-delay:-4.78s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"106\" cy=\"571\" r=\"2.1\" style=\"--node-duration:6.79s;--node-delay:-7.17s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"31\" cy=\"579\" r=\"2.8\" style=\"--node-duration:8.52s;--node-delay:-1.56s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"140\" cy=\"587\" r=\"2.1\" style=\"--node-duration:10.25s;--node-delay:-3.95s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"74\" cy=\"588\" r=\"2.1\" style=\"--node-duration:6.88s;--node-delay:-6.34s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"107\" cy=\"599\" r=\"2.1\" style=\"--node-duration:8.61s;--node-delay:-0.73s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"171\" cy=\"603\" r=\"2.8\" style=\"--node-duration:10.34s;--node-delay:-3.12s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"20\" cy=\"605\" r=\"2.1\" style=\"--node-duration:6.97s;--node-delay:-5.51s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"133\" cy=\"606\" r=\"2.1\" style=\"--node-duration:8.70s;--node-delay:-7.90s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"193\" cy=\"612\" r=\"2.1\" style=\"--node-duration:10.43s;--node-delay:-2.29s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"65\" cy=\"616\" r=\"2.8\" style=\"--node-duration:7.06s;--node-delay:-4.68s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"154\" cy=\"617\" r=\"2.1\" style=\"--node-duration:8.79s;--node-delay:-7.07s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"35\" cy=\"621\" r=\"2.1\" style=\"--node-duration:10.52s;--node-delay:-1.46s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"106\" cy=\"628\" r=\"2.1\" style=\"--node-duration:7.15s;--node-delay:-3.85s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"12\" cy=\"631\" r=\"2.8\" style=\"--node-duration:8.88s;--node-delay:-6.24s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"232\" cy=\"636\" r=\"2.1\" style=\"--node-duration:10.61s;--node-delay:-0.63s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"54\" cy=\"637\" r=\"2.1\" style=\"--node-duration:7.24s;--node-delay:-3.02s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"192\" cy=\"637\" r=\"2.1\" style=\"--node-duration:8.97s;--node-delay:-5.41s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"158\" cy=\"642\" r=\"2.8\" style=\"--node-duration:10.70s;--node-delay:-7.80s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"265\" cy=\"649\" r=\"2.1\" style=\"--node-duration:7.33s;--node-delay:-2.19s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"28\" cy=\"655\" r=\"2.1\" style=\"--node-duration:9.06s;--node-delay:-4.58s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"126\" cy=\"650\" r=\"2.1\" style=\"--node-duration:10.79s;--node-delay:-6.97s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"226\" cy=\"651\" r=\"2.8\" style=\"--node-duration:7.42s;--node-delay:-1.36s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"168\" cy=\"654\" r=\"2.1\" style=\"--node-duration:9.15s;--node-delay:-3.75s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"71\" cy=\"659\" r=\"2.1\" style=\"--node-duration:10.88s;--node-delay:-6.14s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"190\" cy=\"658\" r=\"2.1\" style=\"--node-duration:7.51s;--node-delay:-0.53s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"298\" cy=\"661\" r=\"2.8\" style=\"--node-duration:9.24s;--node-delay:-2.92s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"116\" cy=\"667\" r=\"2.1\" style=\"--node-duration:10.97s;--node-delay:-5.31s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"261\" cy=\"667\" r=\"2.1\" style=\"--node-duration:7.60s;--node-delay:-7.70s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"94\" cy=\"675\" r=\"2.1\" style=\"--node-duration:9.33s;--node-delay:-2.09s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"160\" cy=\"678\" r=\"2.8\" style=\"--node-duration:11.06s;--node-delay:-4.48s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"283\" cy=\"675\" r=\"2.1\" style=\"--node-duration:7.69s;--node-delay:-6.87s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"136\" cy=\"683\" r=\"2.1\" style=\"--node-duration:9.42s;--node-delay:-1.26s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"200\" cy=\"688\" r=\"2.1\" style=\"--node-duration:11.15s;--node-delay:-3.65s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"30\" cy=\"692\" r=\"2.8\" style=\"--node-duration:7.78s;--node-delay:-6.04s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"73\" cy=\"695\" r=\"2.1\" style=\"--node-duration:9.51s;--node-delay:-0.43s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"234\" cy=\"696\" r=\"2.1\" style=\"--node-duration:11.24s;--node-delay:-2.82s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"118\" cy=\"699\" r=\"2.1\" style=\"--node-duration:7.87s;--node-delay:-5.21s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"160\" cy=\"704\" r=\"2.8\" style=\"--node-duration:9.60s;--node-delay:-7.60s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"195\" cy=\"707\" r=\"2.1\" style=\"--node-duration:11.33s;--node-delay:-1.99s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"286\" cy=\"710\" r=\"2.1\" style=\"--node-duration:7.96s;--node-delay:-4.38s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"319\" cy=\"716\" r=\"2.1\" style=\"--node-duration:9.69s;--node-delay:-6.77s\"/><circle class=\"support-art-node\" data-mesh-zone=\"left\" cx=\"350\" cy=\"718\" r=\"2.8\" style=\"--node-duration:11.42s;--node-delay:-1.16s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"120\" cy=\"745\" r=\"2.5\" style=\"--node-duration:8.05s;--node-delay:-3.55s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"197\" cy=\"741\" r=\"1.75\" style=\"--node-duration:9.78s;--node-delay:-5.94s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"318\" cy=\"728\" r=\"1.75\" style=\"--node-duration:11.51s;--node-delay:-0.33s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"161\" cy=\"736\" r=\"1.75\" style=\"--node-duration:8.14s;--node-delay:-2.72s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"280\" cy=\"745\" r=\"1.75\" style=\"--node-duration:9.87s;--node-delay:-5.11s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"377\" cy=\"749\" r=\"2.5\" style=\"--node-duration:11.60s;--node-delay:-7.50s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"480\" cy=\"747\" r=\"1.75\" style=\"--node-duration:8.23s;--node-delay:-1.89s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"571\" cy=\"748\" r=\"1.75\" style=\"--node-duration:9.96s;--node-delay:-4.28s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"657\" cy=\"751\" r=\"1.75\" style=\"--node-duration:11.69s;--node-delay:-6.67s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"836\" cy=\"750\" r=\"1.75\" style=\"--node-duration:8.32s;--node-delay:-1.06s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"197\" cy=\"759\" r=\"2.5\" style=\"--node-duration:10.05s;--node-delay:-3.45s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"330\" cy=\"760\" r=\"1.75\" style=\"--node-duration:11.78s;--node-delay:-5.84s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"449\" cy=\"758\" r=\"1.75\" style=\"--node-duration:8.41s;--node-delay:-0.23s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"553\" cy=\"759\" r=\"1.75\" style=\"--node-duration:10.14s;--node-delay:-2.62s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"653\" cy=\"760\" r=\"1.75\" style=\"--node-duration:6.77s;--node-delay:-5.01s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"745\" cy=\"760\" r=\"2.5\" style=\"--node-duration:8.50s;--node-delay:-7.40s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"843\" cy=\"761\" r=\"1.75\" style=\"--node-duration:10.23s;--node-delay:-1.79s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"134\" cy=\"771\" r=\"1.75\" style=\"--node-duration:6.86s;--node-delay:-4.18s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"276\" cy=\"775\" r=\"1.75\" style=\"--node-duration:8.59s;--node-delay:-6.57s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"409\" cy=\"774\" r=\"1.75\" style=\"--node-duration:10.32s;--node-delay:-0.96s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"532\" cy=\"774\" r=\"2.5\" style=\"--node-duration:6.95s;--node-delay:-3.35s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"642\" cy=\"774\" r=\"1.75\" style=\"--node-duration:8.68s;--node-delay:-5.74s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"748\" cy=\"771\" r=\"1.75\" style=\"--node-duration:10.41s;--node-delay:-0.13s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"857\" cy=\"773\" r=\"1.75\" style=\"--node-duration:7.04s;--node-delay:-2.52s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"38\" cy=\"791\" r=\"1.75\" style=\"--node-duration:8.77s;--node-delay:-4.91s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"206\" cy=\"790\" r=\"2.5\" style=\"--node-duration:10.50s;--node-delay:-7.30s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"364\" cy=\"792\" r=\"1.75\" style=\"--node-duration:7.13s;--node-delay:-1.69s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"508\" cy=\"791\" r=\"1.75\" style=\"--node-duration:8.86s;--node-delay:-4.08s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"633\" cy=\"791\" r=\"1.75\" style=\"--node-duration:10.59s;--node-delay:-6.47s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"752\" cy=\"791\" r=\"1.75\" style=\"--node-duration:7.22s;--node-delay:-0.86s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"873\" cy=\"791\" r=\"2.5\" style=\"--node-duration:8.95s;--node-delay:-3.25s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"99\" cy=\"819\" r=\"1.75\" style=\"--node-duration:10.68s;--node-delay:-5.64s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"300\" cy=\"818\" r=\"1.75\" style=\"--node-duration:7.31s;--node-delay:-0.03s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"467\" cy=\"817\" r=\"1.75\" style=\"--node-duration:9.04s;--node-delay:-2.42s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"614\" cy=\"818\" r=\"1.75\" style=\"--node-duration:10.77s;--node-delay:-4.81s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"753\" cy=\"815\" r=\"2.5\" style=\"--node-duration:7.40s;--node-delay:-7.20s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"839\" cy=\"816\" r=\"1.75\" style=\"--node-duration:9.13s;--node-delay:-1.59s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"247\" cy=\"839\" r=\"1.75\" style=\"--node-duration:10.86s;--node-delay:-3.98s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"442\" cy=\"839\" r=\"1.75\" style=\"--node-duration:7.49s;--node-delay:-6.37s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"600\" cy=\"839\" r=\"1.75\" style=\"--node-duration:9.22s;--node-delay:-0.76s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"757\" cy=\"834\" r=\"2.5\" style=\"--node-duration:10.95s;--node-delay:-3.15s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"191\" cy=\"863\" r=\"1.75\" style=\"--node-duration:7.58s;--node-delay:-5.54s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"404\" cy=\"867\" r=\"1.75\" style=\"--node-duration:9.31s;--node-delay:-7.93s\"/><circle class=\"support-art-node\" data-mesh-zone=\"floor\" cx=\"581\" cy=\"872\" r=\"1.75\" style=\"--node-duration:11.04s;--node-delay:-2.32s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1604\" cy=\"501\" r=\"2.5\" style=\"--node-duration:7.67s;--node-delay:-4.71s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1533\" cy=\"538\" r=\"2.5\" style=\"--node-duration:9.40s;--node-delay:-7.10s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1632\" cy=\"548\" r=\"2.5\" style=\"--node-duration:11.13s;--node-delay:-1.49s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1563\" cy=\"572\" r=\"3.3\" style=\"--node-duration:7.76s;--node-delay:-3.88s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1476\" cy=\"575\" r=\"2.5\" style=\"--node-duration:9.49s;--node-delay:-6.27s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1494\" cy=\"601\" r=\"2.5\" style=\"--node-duration:11.22s;--node-delay:-0.66s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1434\" cy=\"606\" r=\"2.5\" style=\"--node-duration:7.85s;--node-delay:-3.05s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1598\" cy=\"609\" r=\"3.3\" style=\"--node-duration:9.58s;--node-delay:-5.44s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1525\" cy=\"633\" r=\"2.5\" style=\"--node-duration:11.31s;--node-delay:-7.83s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1388\" cy=\"642\" r=\"2.5\" style=\"--node-duration:7.94s;--node-delay:-2.22s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1455\" cy=\"652\" r=\"2.5\" style=\"--node-duration:9.67s;--node-delay:-4.61s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1406\" cy=\"651\" r=\"3.3\" style=\"--node-duration:11.40s;--node-delay:-7.00s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1629\" cy=\"655\" r=\"2.5\" style=\"--node-duration:8.03s;--node-delay:-1.39s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1560\" cy=\"672\" r=\"2.5\" style=\"--node-duration:9.76s;--node-delay:-3.78s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1385\" cy=\"685\" r=\"2.5\" style=\"--node-duration:11.49s;--node-delay:-6.17s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1487\" cy=\"691\" r=\"3.3\" style=\"--node-duration:8.12s;--node-delay:-0.56s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1411\" cy=\"711\" r=\"2.5\" style=\"--node-duration:9.85s;--node-delay:-2.95s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1345\" cy=\"736\" r=\"2.5\" style=\"--node-duration:11.58s;--node-delay:-5.34s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1296\" cy=\"756\" r=\"2.5\" style=\"--node-duration:8.21s;--node-delay:-7.73s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1233\" cy=\"781\" r=\"3.3\" style=\"--node-duration:9.94s;--node-delay:-2.12s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1283\" cy=\"790\" r=\"2.5\" style=\"--node-duration:11.67s;--node-delay:-4.51s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1175\" cy=\"802\" r=\"2.5\" style=\"--node-duration:8.30s;--node-delay:-6.90s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1223\" cy=\"811\" r=\"2.5\" style=\"--node-duration:10.03s;--node-delay:-1.29s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1093\" cy=\"816\" r=\"3.3\" style=\"--node-duration:11.76s;--node-delay:-3.68s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1140\" cy=\"833\" r=\"2.5\" style=\"--node-duration:8.39s;--node-delay:-6.07s\"/><circle class=\"support-art-node\" data-mesh-zone=\"right\" cx=\"1036\" cy=\"838\" r=\"2.5\" style=\"--node-duration:10.12s;--node-delay:-0.46s\"/></g></svg>";
// Company artwork: trace the center of the actual raster lines, not approximate Bezier shortcuts.
// The 1671 × 941 SVG viewBox and CSS centered cover use the same coordinate system.
// Coarse guides restrict the search to the intended line; half-pixel ridge search with
// continuity and smoothing keeps the trace on that line rather than a nearby intersection.
function traceRasterTrack(guide,kind,pixels,width,height){
 const points=[];
 for(let i=1;i<guide.length;i++){
  const [x0,y0]=guide[i-1],[x1,y1]=guide[i],n=Math.max(1,Math.ceil(Math.hypot(x1-x0,y1-y0)/2.5));
  for(let j=0;j<n;j++)points.push([x0+(x1-x0)*j/n,y0+(y1-y0)*j/n]);
 }
 points.push(guide[guide.length-1]);
 const normals=points.map((p,i)=>{
  const a=points[Math.max(0,i-2)],b=points[Math.min(points.length-1,i+2)],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;
  return [-dy/l,dx/l];
 });
 const channel=(x,y)=>{
  const k=(y*width+x)*4,r=pixels[k],g=pixels[k+1],b=pixels[k+2];
  return kind==="red"?r-(g+b)/2:(r+g+b)/3;
 };
 const sample=(x,y)=>{
  x=Math.max(0,Math.min(width-1,x));y=Math.max(0,Math.min(height-1,y));
  const ix=Math.floor(x),iy=Math.floor(y),jx=Math.min(width-1,ix+1),jy=Math.min(height-1,iy+1),u=x-ix,v=y-iy;
  return (channel(ix,iy)*(1-u)+channel(jx,iy)*u)*(1-v)+(channel(ix,jy)*(1-u)+channel(jx,jy)*u)*v;
 };
 const steps=57,mid=28,offset=j=>(j-mid)/2;
 let previous=new Float64Array(steps),next=new Float64Array(steps);
 const parents=[];
 for(let i=0;i<points.length;i++){
  const [x,y]=points[i],[nx,ny]=normals[i],parent=new Int8Array(steps);
  for(let j=0;j<steps;j++){
   const off=offset(j),px=x+nx*off,py=y+ny*off;
   const center=sample(px,py),left=sample(px-nx*4,py-ny*4),right=sample(px+nx*4,py+ny*4);
   const ridge=.75*(center-(left+right)/2)+.25*Math.min(center-left,center-right);
   const score=ridge-.28*Math.abs(off);
   if(i===0){next[j]=score;parent[j]=j;continue;}
   let best=-Infinity,from=j;
   for(let k=Math.max(0,j-4);k<=Math.min(steps-1,j+4);k++){
    const candidate=previous[k]-1.4*Math.abs(k-j)/2;
    if(candidate>best){best=candidate;from=k;}
   }
   next[j]=score+best;parent[j]=from;
  }
  parents.push(parent);[previous,next]=[next,previous];
 }
 let j=0;for(let k=1;k<steps;k++)if(previous[k]>previous[j])j=k;
 const offsets=new Array(points.length);
 for(let i=points.length-1;i>=0;i--){offsets[i]=offset(j);j=parents[i][j];}
 return points.map(([x,y],i)=>{
  let sum=0,weight=0;
  for(let d=-2;d<=2;d++){const k=Math.max(0,Math.min(points.length-1,i+d)),w=3-Math.abs(d);sum+=offsets[k]*w;weight+=w;}
  const off=sum/weight,[nx,ny]=normals[i];
  return [Math.max(0,Math.min(width,x+nx*off)),Math.max(0,Math.min(height,y+ny*off))];
 });
}
const companyTrackGuides=[{"kind":"white","duration":17,"delay":-3,"points":[[0,397],[115,398],[145,401],[170,409],[195,420],[222,439],[250,463],[280,492],[310,526],[340,559],[370,591],[395,613],[420,628],[445,637],[475,642],[505,639],[535,632]]},{"kind":"white","duration":16,"delay":-8,"points":[[619,737],[642,726],[663,706],[688,671],[715,627],[740,586],[768,544],[790,514],[814,488],[843,473],[880,464],[930,456],[1000,443],[1060,429],[1110,413],[1160,392],[1220,361],[1290,325],[1360,288],[1430,253],[1500,220],[1570,191],[1640,166],[1670,158]]},{"kind":"red","duration":15,"delay":-7,"points":[[737,350],[760,313],[790,269],[820,224],[844,187],[861,162],[880,141],[902,123],[926,109],[950,98],[1000,83],[1060,67],[1120,53],[1180,43],[1220,36]]},{"kind":"red","duration":19,"delay":-11,"points":[[792,729],[805,709],[819,688],[835,674],[855,664],[880,657],[930,647],[980,637],[1030,627],[1080,617],[1130,607],[1170,598],[1210,585],[1250,569],[1290,549],[1325,527],[1350,511]]},{"kind":"white","duration":14,"delay":-5,"points":[[658,578],[700,509],[750,428],[800,347],[850,265],[900,185],[950,89],[1009,0]]},{"kind":"white","duration":13,"delay":-2,"points":[[351,184],[385,138],[420,90],[455,42],[486,0]]},{"kind":"white","duration":16,"delay":-9,"points":[[454,139],[480,106],[505,75],[530,46],[551,24],[576,0]]},{"kind":"white","duration":21,"delay":-13,"points":[[1361,501],[1390,482],[1420,465],[1450,450],[1480,439],[1505,431],[1530,426],[1558,421],[1580,417],[1610,410],[1640,404],[1670,399]]}];
if(hero.dataset.art==="certificates"&&layer){
 const svg=layer.querySelector("svg");
 if(svg&&!svg.querySelector(".support-art-tracks")){
  const ns="http://www.w3.org/2000/svg",group=document.createElementNS(ns,"g");
  group.setAttribute("class","support-art-tracks");group.setAttribute("aria-hidden","true");
  group.setAttribute("data-track-alignment","pending");
  const pathData=points=>points.map(([x,y],i)=>(i?"L":"M")+x.toFixed(2)+" "+y.toFixed(2)).join(" ");
  const paths=companyTrackGuides.map(track=>{
   const path=document.createElementNS(ns,"path");
   path.setAttribute("class","support-art-streak"+(track.kind==="red"?" accent":""));
   path.setAttribute("d",pathData(track.points));path.setAttribute("pathLength","1000");
   path.style.setProperty("--streak-duration",track.duration+"s");
   path.style.setProperty("--streak-delay",track.delay+"s");group.append(path);return path;
  });
  svg.append(group);group.style.visibility="hidden";
  const finish=status=>{group.setAttribute("data-track-alignment",status);group.style.removeProperty("visibility");};
  const source=new Image();
  source.onload=()=>{
   try{
    const width=source.naturalWidth,height=source.naturalHeight;
    if(width!==1671||height!==941)throw new Error("Unexpected company artwork dimensions");
    const canvas=document.createElement("canvas");canvas.width=width;canvas.height=height;
    const ctx=canvas.getContext("2d",{willReadFrequently:true});if(!ctx)throw new Error("Canvas unavailable");
    ctx.drawImage(source,0,0);
    const pixels=ctx.getImageData(0,0,width,height).data;
    const traced=companyTrackGuides.map(track=>traceRasterTrack(track.points,track.kind,pixels,width,height));
    traced.forEach((points,i)=>paths[i].setAttribute("d",pathData(points)));
    finish("raster");
   }catch(error){finish("guide");}
  };
  source.onerror=()=>finish("guide");
  const scriptUrl=document.currentScript&&document.currentScript.src;
  source.src=new URL("backgrounds/support-certificates-hero.webp?v=20261206-motion2",scriptUrl||new URL("assets/support-section-hero.js",document.baseURI)).href;
 }
}
const reduced=matchMedia("(prefers-reduced-motion: reduce)");
let visible=typeof IntersectionObserver!=="function",active=false;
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
 const duration=5600+Math.random()*4800,peak=.74+Math.random()*.26;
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
 active=visible&&!document.hidden&&!reduced.matches;
 hero.toggleAttribute("data-art-active",active);
 hero.toggleAttribute("data-art-ready",!reduced.matches);
 for(const animations of [nodeAnimations,pulseAnimations])animations.forEach(animation=>{if(active&&animation.playState==="paused")animation.play();else if(!active&&animation.playState==="running")animation.pause()});
};
if(typeof IntersectionObserver==="function"){const observer=new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting&&e.intersectionRatio>=.05);sync()},{threshold:[0,.05]});observer.observe(hero)}
document.addEventListener("visibilitychange",sync);if(reduced.addEventListener)reduced.addEventListener("change",sync);else if(reduced.addListener)reduced.addListener(sync);sync();
})();
