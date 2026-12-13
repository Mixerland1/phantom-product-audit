/* Focus a letter by redistributing its row and reserving vertical space only on hover. Original links stay intact. */
(() => {
  const media=matchMedia('(min-width:651px) and (hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)');
  const grids=[...document.querySelectorAll('.review-grid')];
  let active=null,row=[],lastX=null,lastY=null;
  const props=['--review-x','--review-y','--review-scale','--review-caption-x','--review-caption-scale','--review-expand'];
  const px=n=>n.toFixed(3)+'px';
  function reset(){
    for(const card of row){card.removeAttribute('data-review-hover');for(const p of props)card.style.removeProperty(p);}
    active=null;row=[];
  }
  function measure(card){
    // CSS transforms do not affect offsets or computed layout sizes.
    const box=card.getBoundingClientRect(),letter=card.querySelector('.review-letter'),caption=card.querySelector('.review-caption');
    const w=parseFloat(getComputedStyle(letter).width),h=parseFloat(getComputedStyle(letter).height),cw=parseFloat(getComputedStyle(caption).width);
    const center=box.left+box.width/2,envelope=Math.max(w,cw);
    return {card,box,w,h,cw,center,envelope,left:center-envelope/2,top:box.top+letter.offsetTop};
  }
  function focus(card){
    if(!media.matches||card===active||document.querySelector('.client-viewer[open]'))return;
    reset();
    const grid=card.closest('.review-grid'),cards=[...grid.querySelectorAll(':scope > .review-card')];
    const cols=getComputedStyle(grid).gridTemplateColumns.trim().split(/\s+/).length;
    if(cols<2)return;
    const index=cards.indexOf(card),start=Math.floor(index/cols)*cols;
    const items=cards.slice(start,start+cols).map(measure),k=index-start,target=items[k];
    if(items.length<2||items.some(m=>!(m.w>0&&m.h>0&&m.envelope>0)))return;
    const otherWidth=items.reduce((sum,m,i)=>sum+(i===k?0:m.envelope),0);
    // Expand only the active row vertically, keeping compact normal spacing.
    const horizontalLimit=(target.envelope+otherWidth*.57)/target.w;
    const scale=Math.min(1.468,horizontalLimit);
    if(!(scale>1.015))return;
    const targetWidth=Math.max(target.w*scale,target.cw);
    const delta=targetWidth-target.envelope,shrink=1-delta/otherWidth;
    // Keep original outer row bounds and all baseline gaps. Edge letters grow inward.
    const gaps=items.slice(1).map((m,i)=>m.left-(items[i].left+items[i].envelope));
    if(gaps.some(g=>g<0)||shrink<.429)return;
    const expanded=target.h*(scale-1);
    const dy=0;
    let cursor=items[0].left;
    row=items.map(m=>m.card);active=card;
    items.forEach((m,i)=>{
      const s=i===k?scale:shrink,ew=i===k?targetWidth:m.envelope*s,newCenter=cursor+ew/2,dx=newCenter-m.center;
      m.card.style.setProperty('--review-x',px(dx-(m.w*(s-1))/2));
      m.card.style.setProperty('--review-caption-x',px(dx));
      m.card.style.setProperty('--review-y',px(dy));
      m.card.style.setProperty('--review-expand',px(i===k?expanded:0));
      m.card.style.setProperty('--review-scale',s.toFixed(5));
      m.card.style.setProperty('--review-caption-scale',(i===k?1:s).toFixed(5));
      m.card.setAttribute('data-review-hover',i===k?'active':'neighbor');
      cursor+=ew+(gaps[i]||0);
    });
  }
  for(const grid of grids){
    // Actual pointer movement, not layout-driven mouseover/out, selects a letter.
    grid.addEventListener('pointermove',e=>{
      if(!media.matches||e.pointerType!=='mouse')return;
      if(e.clientX===lastX&&e.clientY===lastY)return;
      lastX=e.clientX;lastY=e.clientY;
      const letter=e.target.closest('.review-letter');
      if(letter&&grid.contains(letter))focus(letter.closest('.review-card'));
      else if(active&&!active.contains(e.target))reset();
    });
    grid.addEventListener('pointerleave',()=>{reset();lastX=null;lastY=null;});
    grid.addEventListener('click',()=>reset(),true);
  }
  const clear=()=>{reset();lastX=null;lastY=null;};
  media.addEventListener('change',clear);
  window.addEventListener('resize',clear,{passive:true});
  window.addEventListener('scroll',clear,{passive:true});
  window.addEventListener('blur',clear);
})();
