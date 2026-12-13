/* Certificate gallery: complete local page sequence, stable viewport fit and native PDF fallback. */
(() => {
  const dialog=document.querySelector('.client-viewer');
  if(!dialog||typeof dialog.showModal!=='function')return;
  const title=dialog.querySelector('h2'),frame=dialog.querySelector('.client-viewer-frame'),stage=dialog.querySelector('.client-viewer-stage'),counter=dialog.querySelector('.client-viewer-counter'),prev=dialog.querySelector('.client-viewer-prev'),next=dialog.querySelector('.client-viewer-next'),close=dialog.querySelector('.client-viewer-close'),minus=dialog.querySelector('.client-viewer-minus'),plus=dialog.querySelector('.client-viewer-plus'),error=dialog.querySelector('.client-viewer-error');
  const links=[...document.querySelectorAll('.certificate-gallery .review-letter[data-viewer-pages]')];
  let pos=0,page=0,trigger=null,oldOverflow='',image=null,returnX=0,returnY=0;
  let zoomStep=0;const maxStep=8;
  // A scrollable stage is never smaller than the viewport or the scaled image.
  // This avoids unsafe flex alignment and negative, unreachable overflow.
  function zoomAnchor(){
    if(!image||!image.naturalWidth)return {x:.5,y:.5};
    const b=image.getBoundingClientRect(),f=frame.getBoundingClientRect();
    const axis=(center,start,size)=>Math.abs(center-start-size/2)<=2?.5:Math.max(0,Math.min(1,(center-start)/size));
    return {x:b.width?axis(f.left+frame.clientLeft+frame.clientWidth/2,b.left,b.width):.5,
            y:b.height?axis(f.top+frame.clientTop+frame.clientHeight/2,b.top,b.height):.5};
  }
  function applyZoom(anchor={x:.5,y:.5}){
    const zoomed=zoomStep>0;frame.classList.toggle('is-zoomed',zoomed);
    if(image&&image.naturalWidth&&image.naturalHeight){
      const fit=Math.min(frame.offsetWidth/image.naturalWidth,frame.offsetHeight/image.naturalHeight);
      const scale=fit*(1+zoomStep*.25),width=Math.max(1,Math.floor(image.naturalWidth*scale)),height=Math.max(1,Math.floor(image.naturalHeight*scale));
      stage.style.width='max(100%, '+Math.ceil(width)+'px)';
      stage.style.height='max(100%, '+Math.ceil(height)+'px)';
      image.style.width=width+'px';
      image.style.height=height+'px';
      const b=image.getBoundingClientRect(),f=frame.getBoundingClientRect();
      frame.scrollTo({left:frame.scrollLeft+b.left+b.width*anchor.x-f.left-frame.clientLeft-frame.clientWidth/2,top:frame.scrollTop+b.top+b.height*anchor.y-f.top-frame.clientTop-frame.clientHeight/2,behavior:'instant'});
    }else{
      stage.style.removeProperty('width');stage.style.removeProperty('height');
      if(image){image.style.removeProperty('width');image.style.removeProperty('height');}
      frame.scrollTo({left:0,top:0,behavior:'instant'});
    }
    minus.disabled=zoomStep===0;plus.disabled=zoomStep===maxStep;
  }
  function resetZoom(){zoomStep=0;applyZoom();}
  function changeZoom(delta){if(!image||!image.complete||!image.naturalWidth)return;const anchor=zoomAnchor();zoomStep=Math.max(0,Math.min(maxStep,zoomStep+delta));applyZoom(anchor);if(document.activeElement===minus&&minus.disabled)plus.focus({preventScroll:true});else if(document.activeElement===plus&&plus.disabled)minus.focus({preventScroll:true});}
  function render(){
    if(image){image.remove();image=null;}
    resetZoom();error.hidden=true;plus.disabled=true;
    const link=links[pos],pages=link.dataset.viewerPages.split(' ');
    title.textContent=link.closest('.review-card').querySelector('h3').textContent;
    const current=document.createElement('img');image=current;
    current.alt=title.textContent+' — страница '+(page+1);current.style.visibility='hidden';
    current.addEventListener('error',()=>{if(image===current){error.hidden=false;plus.disabled=true;}});
    current.addEventListener('load',()=>{if(image===current){error.hidden=true;applyZoom();current.style.visibility='visible';}});
    current.addEventListener('click',closeViewer);stage.append(current);current.src=pages[page];
    counter.textContent=(page+1)+' / '+pages.length;
    const focused=document.activeElement,first=page===0,last=page===pages.length-1;
    if(focused===next&&last&&!first){prev.disabled=false;prev.focus({preventScroll:true});}
    else if(focused===prev&&first&&!last){next.disabled=false;next.focus({preventScroll:true});}
    prev.disabled=first;next.disabled=last;
  }
  function change(delta){const n=page+delta,pages=links[pos].dataset.viewerPages.split(' ');if(n>=0&&n<pages.length){page=n;render();}}
  links.forEach((link,index)=>link.addEventListener('click',e=>{
    if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||dialog.open)return;
    e.preventDefault();pos=index;page=0;trigger=link;returnX=window.scrollX;returnY=window.scrollY;
    oldOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();render();close.focus();
  }));
  prev.addEventListener('click',()=>change(-1));next.addEventListener('click',()=>change(1));close.addEventListener('click',closeViewer);
  plus.addEventListener('click',()=>changeZoom(1));minus.addEventListener('click',()=>changeZoom(-1));
  window.addEventListener('resize',()=>{if(dialog.open)applyZoom(zoomAnchor());});
  dialog.addEventListener('keydown',e=>{if(frame.classList.contains('is-zoomed'))return;if(e.key==='ArrowLeft'){e.preventDefault();change(-1);}else if(e.key==='ArrowRight'){e.preventDefault();change(1);}});
  function cleanup(){if(!trigger)return;const returnFocus=trigger;trigger=null;document.body.style.overflow=oldOverflow;if(image){image.remove();image=null;}resetZoom();returnFocus.focus({preventScroll:true});window.scrollTo({left:returnX,top:returnY,behavior:'instant'});}
  function closeViewer(){if(!dialog.open)return;dialog.close();cleanup();}
  dialog.addEventListener('close',()=>{if(!dialog.open)cleanup();});
  dialog.addEventListener('cancel',e=>{e.preventDefault();closeViewer();});
})();
