/* Register the moving highlights to the actual luminous ridges of the existing
   news background. No new raster asset; run once on this page, in source pixels.
   The SVG uses the same center/cover transformation as the CSS background. */
(()=>{
  "use strict";
  const svg=document.querySelector(".news-hero-signals");
  if(!svg)return;
  const paths=Array.from(svg.querySelectorAll(".news-hero-pulse"));
  const W=1672,H=941;
  // Hand-identified guide points delimit each distinct vein, not the animation
  // trajectory itself. Bright ridge centres are measured in the original pixels.
  const guides=[
    [[800,526],[900,487],[1000,446],[1100,411],[1200,376],[1300,340],[1400,295],[1500,247],[1600,200],[1668,168]],
    [[500,712],[600,709],[700,698],[800,683],[900,660],[1000,631],[1100,602],[1200,572],[1300,539],[1400,507],[1500,482],[1600,466],[1668,463]],
    [[840,731],[940,705],[1040,663],[1140,612],[1240,556],[1340,500],[1440,446],[1540,400],[1640,374],[1668,368]],
    [[900,401],[1000,365],[1100,321],[1200,276],[1300,232],[1400,186],[1500,140],[1600,93],[1668,60]]
  ];
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  function trace(data,guide){
    const luma=(x,y)=>{
      const i=(clamp(Math.round(y),0,H-1)*W+clamp(Math.round(x),0,W-1))*4;
      return .2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
    };
    function ridge(x,y){
      let sum=0;
      for(const dx of [-2,0,2]){
        const mid=luma(x+dx,y);
        sum+=mid-(luma(x+dx,y-7)+luma(x+dx,y+7))/2;
      }
      return sum/3;
    }
    const points=[];
    let segment=0;
    const start=guide[0][0],end=guide[guide.length-1][0];
    for(let x=start;x<=end;x+=4){
      while(segment+1<guide.length-1&&x>guide[segment+1][0])segment++;
      const [x0,y0]=guide[segment],[x1,y1]=guide[segment+1];
      const expected=y0+(y1-y0)*(x-x0)/(x1-x0);
      // Search only the narrow corridor belonging to this specific vein.
      let best=Math.round(expected),bestScore=-Infinity;
      for(let y=Math.max(8,Math.round(expected)-22);y<=Math.min(H-9,Math.round(expected)+22);y++){
        const score=ridge(x,y)-.055*Math.abs(y-expected);
        if(score>bestScore){bestScore=score;best=y;}
      }
      points.push([x,best]);
    }
    // A short symmetric median removes isolated compression noise without
    // shifting an actual curve sideways or adding arbitrary freehand motion.
    const smooth=points.map(([x,y],i)=>{
      const ys=points.slice(Math.max(0,i-2),i+3).map(p=>p[1]).sort((a,b)=>a-b);
      return [x,ys[Math.floor(ys.length/2)]];
    });
    const measured=smooth.map(([x,y])=>ridge(x,y));
    return {d:smooth.map(([x,y],i)=>(i?"L":"M")+x+" "+y).join(" "),
      samples:smooth.length,positive:measured.filter(n=>n>0).length,
      mean:measured.reduce((a,b)=>a+b,0)/measured.length};
  }
  const img=new Image();
  img.onload=()=>{
    try{
      if(img.naturalWidth!==W||img.naturalHeight!==H)throw Error("Background dimensions changed");
      const canvas=document.createElement("canvas");
      canvas.width=W;canvas.height=H;
      const ctx=canvas.getContext("2d",{willReadFrequently:true});
      if(!ctx)throw Error("Canvas unavailable");
      ctx.drawImage(img,0,0);
      const data=ctx.getImageData(0,0,W,H).data;
      const traces=guides.map(g=>trace(data,g));
      // If a line cannot be identified, suppress that pulse instead of
      // displaying a light that wanders across unrelated background pixels.
      let active=0;
      traces.forEach((v,i)=>{
        const good=v.mean>.25&&v.positive/v.samples>.50;
        paths[i].setAttribute("d",v.d);
        paths[i].dataset.veinSamples=String(v.samples);
        paths[i].dataset.veinMean=v.mean.toFixed(3);
        paths[i].dataset.veinPositive=(v.positive/v.samples).toFixed(3);
        if(!good)paths[i].style.display="none";else active++;
      });
      if(active>0){
        svg.dataset.veinsActive=String(active);
        svg.dataset.veinsReady="true";
      }
    }catch(error){
      // A file:// preview may forbid pixel reads. No off-vein fallback.
      svg.dataset.veinsReady="unavailable";
    }
  };
  img.onerror=()=>{svg.dataset.veinsReady="unavailable";};
  img.src=new URL("assets/backgrounds/news-hero-original-20261117.webp",document.baseURI).href;
})();
