(() => {
  const nav = document.querySelector('main > .product-section-nav');
  if (!nav) return;
  const main = nav.parentElement;
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const entries = links.map(link => ({link,target:document.getElementById(link.hash.slice(1))})).filter(e => e.target);
  entries.forEach(({target}) => target.classList.add('product-section-target'));
  const context = main.querySelector(':scope > .solutions-switcher, :scope > .product-switcher, :scope > .context-nav');
  const measure = () => {
    const sticky = context && ['sticky','fixed'].includes(getComputedStyle(context).position);
    main.style.setProperty('--product-context-height', (sticky ? Math.ceil(context.getBoundingClientRect().height) : 0) + 'px');
    main.style.setProperty('--product-section-nav-height', Math.ceil(nav.getBoundingClientRect().height) + 'px');
    main.style.setProperty('--product-scroll-padding', (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0) + 'px');
  };
  measure();
  if ('ResizeObserver' in window) {
    const observer = new ResizeObserver(measure);
    observer.observe(nav);
    if (context) observer.observe(context);
  }
  window.addEventListener('resize', measure, {passive:true});
  let pending = false;
  const update = () => {
    pending = false;
    const rect = nav.getBoundingClientRect();
    const stickyTop = parseFloat(getComputedStyle(nav).top) || 0;
    const offset = Math.min(rect.bottom, stickyTop + rect.height) + 24;
    const rootPadding = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
    // The four semantic destinations need not be in label order in the original content.
    const visible = entries.map(e => ({...e,top:e.target.getBoundingClientRect().top}))
      .filter(e => e.top <= Math.max(offset, (parseFloat(getComputedStyle(e.target).scrollMarginTop) || 0) + rootPadding + 12))
      .sort((a,b) => b.top - a.top);
    const active = visible[0]?.link || links[0];
    links.forEach(link => {
      if (link === active) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    });
  };
  const schedule = () => {
    if (!pending) {pending = true;requestAnimationFrame(update);}
  };
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', schedule, {passive:true});
  window.addEventListener('hashchange', schedule);
  // Native anchor jumps work with JavaScript disabled; the script only measures and marks.
  update();
})();
