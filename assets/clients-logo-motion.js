/* One complete 3D turn on mouse entry, never a looping CSS hover animation. */
(() => {
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const active = new Map();
  function stopAll(){for(const animation of active.values())animation.cancel();active.clear();}
  const allowed = () => fine.matches && !reduced.matches;
  for (const tile of document.querySelectorAll('.client-logo')) {
    const logo = tile.querySelector('img');
    if (!logo || typeof logo.animate !== 'function') continue;
    tile.addEventListener('pointerenter', event => {
      if(event.pointerType !== 'mouse' || !allowed() || active.has(logo)) return;
      const animation = logo.animate(
        [{transform:'rotateY(0deg)'},{transform:'rotateY(360deg)'}],
        {duration:1680,easing:'cubic-bezier(.36,.03,.24,1)',iterations:1,fill:'none'}
      );
      active.set(logo,animation);
      const release=()=>{if(active.get(logo)===animation)active.delete(logo);};
      animation.addEventListener('finish',release,{once:true});
      animation.addEventListener('cancel',release,{once:true});
    });
  }
  for(const query of [fine,reduced])query.addEventListener('change',()=>{if(!allowed())stopAll();});
})();
