(() => {
  const section = document.querySelector(".pro-benefits");
  if (!section || !("IntersectionObserver" in window)) return;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let visible = false;
  const sync = () => section.toggleAttribute("data-pro-motion", visible && !document.hidden && !reduced.matches);
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }).observe(section);
  document.addEventListener("visibilitychange", sync);
  reduced.addEventListener("change", sync);
})();
