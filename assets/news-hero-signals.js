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
    // Follow one coherent ridge over its entire length, not the brightest
    // pixel in each column. The guide is a hard corridor; the dynamic path
    // cannot jump between competing ridges or cross to a neighbouring vein.
    const expected=[];
    let segment=0;
    for(let x=guide[0][0];x<=guide[guide.length-1][0];x+=4){
      while(segment+1<guide.length-1&&x>guide[segment+1][0])segment++;
      const [x0,y0]=guide[segment],[x1,y1]=guide[segment+1];
      expected.push([x,Math.round(y0+(y1-y0)*(x-x0)/(x1-x0))]);
    }
    const radius=14, width=radius*2+1;
    const parents=[];
    let prev=Array(width).fill(-Infinity);
    for(let i=0;i<expected.length;i++){
      const [x,y0]=expected[i], next=Array(width).fill(-Infinity);
      const back=Array(width).fill(-1);
      for(let j=0;j<width;j++){
        const offset=j-radius,y=y0+offset;
        if(y<8||y>H-9)continue;
        const signal=clamp(ridge(x,y),-4,6)-.16*Math.abs(offset);
        if(i===0){next[j]=signal;continue;}
        for(let k=Math.max(0,j-1);k<=Math.min(width-1,j+1);k++){
          const dy=y-(expected[i-1][1]+k-radius);
          if(Math.abs(dy)>4)continue;
          const score=prev[k]+signal-.9*Math.abs(j-k);
          if(score>next[j]){next[j]=score;back[j]=k;}
        }
      }
      parents.push(back);prev=next;
    }
    let j=prev.indexOf(Math.max(...prev));
    const points=Array(expected.length);
    for(let i=expected.length-1;i>=0;i--){
      const [x,y]=expected[i];points[i]=[x,y+j-radius];
      j=parents[i][j];
    }
    // Smooth only in the same fixed corridor. A weighted symmetric kernel
    // removes the remaining pixel stair-steps without introducing overshoot.
    const weights=[1,2,3,4,3,2,1];
    const smooth=points.map(([x,y],i)=>{
      let sum=0,total=0;
      for(let k=-3;k<=3;k++){
        if(i+k<0||i+k>=points.length)continue;
        sum+=points[i+k][1]*weights[k+3];total+=weights[k+3];
      }
      return [x,clamp(sum/total,expected[i][1]-radius,expected[i][1]+radius)];
    });
    const measured=smooth.map(([x,y])=>ridge(x,y));
    return {d:smooth.map(([x,y],i)=>(i?"L":"M")+x+" "+y.toFixed(2)).join(" "),
      samples:smooth.length,positive:measured.filter(n=>n>0).length,
      mean:measured.reduce((a,b)=>a+b,0)/measured.length,
      maxStep:Math.max(...smooth.slice(1).map((p,i)=>Math.abs(p[1]-smooth[i][1]))),
      maxOffset:Math.max(...smooth.map((p,i)=>Math.abs(p[1]-expected[i][1])))};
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
        const good=v.mean>.25&&v.positive/v.samples>.50&&v.maxStep<=4&&v.maxOffset<=14;
        paths[i].setAttribute("d",v.d);
        paths[i].dataset.veinSamples=String(v.samples);
        paths[i].dataset.veinMean=v.mean.toFixed(3);
        paths[i].dataset.veinPositive=(v.positive/v.samples).toFixed(3);
        paths[i].dataset.veinMaxStep=v.maxStep.toFixed(3);
        paths[i].dataset.veinMaxOffset=v.maxOffset.toFixed(3);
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
