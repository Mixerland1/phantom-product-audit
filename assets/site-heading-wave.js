/* The heading accent stays static without JS or with reduced motion. */
(() => {
  "use strict";
  if (!("IntersectionObserver" in window) || !window.matchMedia) return;
  const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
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
      const pulse = document.createElement("span");
      pulse.className = "mdis-heading-wave-pulse";
      const peaks = [8, 12, 18, 24, 18, 12, 8];
      for (let i = 0; i < peaks.length; i++) {
        const bar = document.createElement("i");
        bar.style.setProperty("--mdis-wave-offset", (i * 200) + "ms");
        const lift = peaks[i] - 6;
        bar.style.setProperty("--mdis-wave-rise", (6 + lift * 4 / 9) + "px");
        bar.style.setProperty("--mdis-wave-peak", peaks[i] + "px");
        bar.style.setProperty("--mdis-wave-fall", (6 + lift * 5 / 9) + "px");
        bar.style.setProperty("--mdis-wave-tail", (6 + lift * 2 / 9) + "px");
        pulse.append(bar);
      }
      track.append(pulse);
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
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install, {once:true});
  else install();
})();
