/* Direct original letter links; viewport-filling accessible viewer, native link fallback. */
(() => {
  const dialog=document.querySelector('.client-viewer');
  if(!dialog||typeof dialog.showModal!=='function')return;
  const title=dialog.querySelector('h2'),frame=dialog.querySelector('.client-viewer-frame'),counter=dialog.querySelector('.client-viewer-counter'),prev=dialog.querySelector('.client-viewer-prev'),next=dialog.querySelector('.client-viewer-next'),close=dialog.querySelector('.client-viewer-close'),minus=dialog.querySelector('.client-viewer-minus'),plus=dialog.querySelector('.client-viewer-plus'),error=dialog.querySelector('.client-viewer-error');
  const links=[...document.querySelectorAll('.review-letter')];
  let pos=0,trigger=null,oldOverflow='',image=null,returnX=0,returnY=0;
  let zoomStep=0;const maxStep=8;
  function applyZoom(){
    const zoomed=zoomStep>0;frame.classList.toggle('is-zoomed',zoomed);
    if(image){if(zoomed&&image.naturalWidth&&image.naturalHeight){const fit=Math.min(1,frame.clientWidth/image.naturalWidth,frame.clientHeight/image.naturalHeight);image.style.width=(image.naturalWidth*fit*(1+zoomStep*.25))+'px';}else image.style.removeProperty('width');}
    minus.disabled=zoomStep===0;plus.disabled=zoomStep===maxStep;
    if(!zoomed)frame.scrollTo(0,0);
  }
  function resetZoom(){zoomStep=0;applyZoom();}
  function changeZoom(delta){zoomStep=Math.max(0,Math.min(maxStep,zoomStep+delta));applyZoom();if(document.activeElement===minus&&minus.disabled)plus.focus({preventScroll:true});else if(document.activeElement===plus&&plus.disabled)minus.focus({preventScroll:true});}
  function render(){
    resetZoom();error.hidden=true;
    const link=links[pos],src=link.getAttribute('href');
    title.textContent=link.closest('.review-card').querySelector('h3').textContent;
    if(!image){image=document.createElement('img');image.addEventListener('error',()=>{error.hidden=false;});image.addEventListener('load',()=>{error.hidden=true;applyZoom();});image.addEventListener('click',closeViewer);}
    image.alt=link.querySelector('img').alt;image.src=link.dataset.viewerSrc||link.querySelector('img').getAttribute('src')||src;if(!image.isConnected)frame.append(image);
    counter.textContent=(pos+1)+' / '+links.length;
    const focused=document.activeElement,first=pos===0,last=pos===links.length-1;
    if(focused===next&&last&&!first){prev.disabled=false;prev.focus({preventScroll:true});}
    else if(focused===prev&&first&&!last){next.disabled=false;next.focus({preventScroll:true});}
    prev.disabled=first;next.disabled=last;
  }
  function change(delta){const n=pos+delta;if(n>=0&&n<links.length){pos=n;render();}}
  links.forEach((link,index)=>link.addEventListener('click',e=>{
    if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||dialog.open)return;
    e.preventDefault();pos=index;trigger=link;returnX=window.scrollX;returnY=window.scrollY;
    oldOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();render();close.focus();
  }));
  prev.addEventListener('click',()=>change(-1));next.addEventListener('click',()=>change(1));close.addEventListener('click',closeViewer);
  plus.addEventListener('click',()=>changeZoom(1));minus.addEventListener('click',()=>changeZoom(-1));
  window.addEventListener('resize',()=>{if(dialog.open)applyZoom();});
  dialog.addEventListener('keydown',e=>{if(frame.classList.contains('is-zoomed'))return;if(e.key==='ArrowLeft'){e.preventDefault();change(-1);}else if(e.key==='ArrowRight'){e.preventDefault();change(1);}});
  function cleanup(){if(!trigger)return;const returnFocus=trigger;trigger=null;document.body.style.overflow=oldOverflow;if(image){image.remove();image=null;}resetZoom();returnFocus.focus({preventScroll:true});window.scrollTo({left:returnX,top:returnY,behavior:'instant'});}
  function closeViewer(){if(!dialog.open)return;dialog.close();cleanup();}
  dialog.addEventListener('close',()=>{if(!dialog.open)cleanup();});
  dialog.addEventListener('cancel',e=>{e.preventDefault();closeViewer();});
})();
