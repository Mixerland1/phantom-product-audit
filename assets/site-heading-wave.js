/* The heading accent stays static without JS or with reduced motion. */
(() => {
  "use strict";
  if (!("IntersectionObserver" in window) || !window.matchMedia) return;
  const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
  const compact = window.matchMedia("(max-width: 560px)");
  const selector = "main h1, main h2.mdis-section-title > .mdis-heading-label, main h2.mdis-section-title-existing";
  let observer = null;
  const tracks = new Map();

  function syncVisibility() {
    document.documentElement.classList.toggle("mdis-wave-document-hidden", document.hidden);
  }

  function remove() {
    if (observer) observer.disconnect();
    observer = null;
    for (const [host, track] of tracks) {
      host.classList.remove("mdis-wave-ready");
      track.remove();
    }
    tracks.clear();
  }

  function install() {
    if (preference.matches) { remove(); return; }
    if (observer) return;
    observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        entry.target.toggleAttribute("data-wave-visible", entry.isIntersecting);
      }
    });
    document.querySelectorAll(selector).forEach((host, index) => {
      const rect = host.getBoundingClientRect();
      if (rect.width < 10 || rect.height < 10 ||
          host.closest("[hidden],[aria-hidden='true']") ||
          getComputedStyle(host).visibility !== "visible") return;
      const track = document.createElement("span");
      track.className = "mdis-heading-wave-track";
      track.setAttribute("aria-hidden", "true");
      track.style.setProperty("--mdis-wave-delay", (650 + (index % 4) * 750) + "ms");
      const axis = document.createElement("span");
      axis.className = "mdis-heading-wave-axis";
      const pulse = document.createElement("span");
      pulse.className = "mdis-heading-wave-pulse";
      const peaks = host.tagName === "H1" && compact.matches
        ? [8, 11, 15, 20, 24, 20, 15, 11, 8]
        : [8, 10, 12, 16, 20, 24, 20, 16, 12, 10, 8];
      const segment = (kind, offset) => {
        const part = document.createElement("span");
        part.className = "mdis-wave-axis-" + kind;
        if (offset !== undefined) part.style.setProperty("--mdis-wave-offset", offset + "ms");
        axis.append(part);
      };
      segment("cap");
      for (let i = 0; i < peaks.length; i++) {
        const bar = document.createElement("i");
        bar.style.setProperty("--mdis-wave-offset", (i * 75) + "ms");
        const lift = peaks[i];
        bar.style.setProperty("--mdis-wave-low", (lift * .3) + "px");
        bar.style.setProperty("--mdis-wave-peak", peaks[i] + "px");
        bar.style.setProperty("--mdis-wave-mid", (lift * .65) + "px");
        bar.style.setProperty("--mdis-wave-high", (lift * .9) + "px");
        pulse.append(bar);
        segment("base", i * 75);
        if (i < peaks.length - 1) segment("gap", i * 75);
      }
      segment("cap");
      track.append(axis, pulse);
      host.append(track);
      host.classList.add("mdis-wave-ready");
      tracks.set(host, track);
      observer.observe(track);
    });
    syncVisibility();
  }
  document.addEventListener("visibilitychange", syncVisibility);
  if (preference.addEventListener) preference.addEventListener("change", install);
  else preference.addListener(install);
  const resize = () => { remove(); install(); };
  if (compact.addEventListener) compact.addEventListener("change", resize);
  else compact.addListener(resize);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install, {once:true});
  else install();
})();
