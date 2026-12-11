/* Local, accessible original-document viewer; native details/links without JS. */
(() => {
  const dialog=document.querySelector('.client-viewer');
  if(!dialog||typeof dialog.showModal!=='function')return;
  const title=dialog.querySelector('h2'),frame=dialog.querySelector('.client-viewer-frame'),counter=dialog.querySelector('.client-viewer-counter'),prev=dialog.querySelector('.client-viewer-prev'),next=dialog.querySelector('.client-viewer-next'),close=dialog.querySelector('.client-viewer-close'),zoom=dialog.querySelector('.client-viewer-zoom'),original=dialog.querySelector('.client-viewer-original'),error=dialog.querySelector('.client-viewer-error');
  let links=[],pos=0,trigger=null,oldOverflow='',image=null;
  function resetZoom(){frame.classList.remove('is-zoomed');zoom.setAttribute('aria-pressed','false');zoom.textContent='Увеличить';frame.scrollTo(0,0);}
  function render(){resetZoom();error.hidden=true;if(!image){image=document.createElement('img');image.addEventListener('error',()=>{error.hidden=false;});image.addEventListener('load',()=>{error.hidden=true;});}image.alt=title.textContent+' — документ '+(pos+1);image.src=links[pos];if(!image.isConnected)frame.append(image);original.href=links[pos];counter.textContent=(pos+1)+' / '+links.length;const focused=document.activeElement;const first=pos===0,last=pos===links.length-1; if(focused===next&&last){prev.disabled=false;prev.focus({preventScroll:true});}else if(focused===prev&&first){next.disabled=false;next.focus({preventScroll:true});}prev.disabled=first;next.disabled=last;}
  function change(delta){const n=pos+delta;if(n>=0&&n<links.length){pos=n;render();}}
  for(const detail of document.querySelectorAll('.client-materials')){
    const summary=detail.querySelector('summary');
    summary.addEventListener('click',e=>{
      const urls=[...detail.querySelectorAll('.client-document-links a')].map(a=>a.getAttribute('href'));
      if(!urls.length)return;
      e.preventDefault();detail.open=false;links=urls;pos=0;trigger=summary;title.textContent=detail.closest('.client-card').querySelector('h2').textContent;
      oldOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();render();close.focus();
    });
  }
  prev.addEventListener('click',()=>change(-1));next.addEventListener('click',()=>change(1));close.addEventListener('click',closeViewer);
  zoom.addEventListener('click',()=>{if(frame.classList.contains('is-zoomed'))resetZoom();else{frame.classList.add('is-zoomed');zoom.setAttribute('aria-pressed','true');zoom.textContent='По размеру экрана';}});
  dialog.addEventListener('keydown',e=>{if(frame.classList.contains('is-zoomed'))return;if(e.key==='ArrowLeft'){e.preventDefault();change(-1);}else if(e.key==='ArrowRight'){e.preventDefault();change(1);}});
  dialog.addEventListener('click',e=>{if(e.target===dialog){const b=dialog.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)closeViewer();}});
  function cleanup(){if(!trigger)return;const returnFocus=trigger;trigger=null;document.body.style.overflow=oldOverflow;if(image){image.remove();image=null;}original.removeAttribute('href');resetZoom();links=[];pos=0;returnFocus.focus({preventScroll:true});}
  function closeViewer(){if(!dialog.open)return;dialog.close();cleanup();}
  // Native close events are queued. Never clean up a newly reopened dialog.
  dialog.addEventListener('close',()=>{if(!dialog.open)cleanup();});
  dialog.addEventListener('cancel',e=>{e.preventDefault();closeViewer();});
})();
