/* Direct original letter links; viewport-filling accessible viewer, native link fallback. */
(() => {
  const dialog=document.querySelector('.client-viewer');
  if(!dialog||typeof dialog.showModal!=='function')return;
  const title=dialog.querySelector('h2'),frame=dialog.querySelector('.client-viewer-frame'),counter=dialog.querySelector('.client-viewer-counter'),prev=dialog.querySelector('.client-viewer-prev'),next=dialog.querySelector('.client-viewer-next'),close=dialog.querySelector('.client-viewer-close'),zoom=dialog.querySelector('.client-viewer-zoom'),original=dialog.querySelector('.client-viewer-original'),error=dialog.querySelector('.client-viewer-error');
  const links=[...document.querySelectorAll('.review-letter')];
  let pos=0,trigger=null,oldOverflow='',image=null,returnX=0,returnY=0;
  function resetZoom(){frame.classList.remove('is-zoomed');zoom.setAttribute('aria-pressed','false');zoom.textContent='Увеличить';frame.scrollTo(0,0);}
  function render(){
    resetZoom();error.hidden=true;
    const link=links[pos],src=link.getAttribute('href');
    title.textContent=link.closest('.review-card').querySelector('h3').textContent;
    if(!image){image=document.createElement('img');image.addEventListener('error',()=>{error.hidden=false;});image.addEventListener('load',()=>{error.hidden=true;});}
    image.alt=link.querySelector('img').alt;image.src=link.dataset.viewerSrc||link.querySelector('img').getAttribute('src')||src;if(!image.isConnected)frame.append(image);original.href=src;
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
  zoom.addEventListener('click',()=>{if(frame.classList.contains('is-zoomed'))resetZoom();else{frame.classList.add('is-zoomed');zoom.setAttribute('aria-pressed','true');zoom.textContent='По размеру экрана';}});
  dialog.addEventListener('keydown',e=>{if(frame.classList.contains('is-zoomed'))return;if(e.key==='ArrowLeft'){e.preventDefault();change(-1);}else if(e.key==='ArrowRight'){e.preventDefault();change(1);}});
  function cleanup(){if(!trigger)return;const returnFocus=trigger;trigger=null;document.body.style.overflow=oldOverflow;if(image){image.remove();image=null;}original.removeAttribute('href');resetZoom();returnFocus.focus({preventScroll:true});window.scrollTo({left:returnX,top:returnY,behavior:'instant'});}
  function closeViewer(){if(!dialog.open)return;dialog.close();cleanup();}
  dialog.addEventListener('close',()=>{if(!dialog.open)cleanup();});
  dialog.addEventListener('cancel',e=>{e.preventDefault();closeViewer();});
})();
