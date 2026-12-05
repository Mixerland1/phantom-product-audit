/* RUTUBE iframe API: https://rutube.ru/info/embed/ */
(() => {
  const iframe = document.querySelector('.publication-video iframe');
  const chapters = document.querySelector('.publication-chapters');
  if (!iframe || !chapters) return;
  const origin = 'https://rutube.ru';
  const base = new URL(iframe.src);
  if (base.origin !== origin || !/^\/play\/embed\/[a-f0-9]+\/$/.test(base.pathname)) return;
  let started = false;
  window.addEventListener('message', event => {
    if (event.origin !== origin || event.source !== iframe.contentWindow) return;
    let message;
    try { message = typeof event.data === 'string' ? JSON.parse(event.data) : event.data; }
    catch (_) { return; }
    if (!message || typeof message !== 'object') return;
    if (message.type === 'player:playStart') started = true;
  });
  chapters.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('a[data-video-start]');
    if (!link || !chapters.contains(link)) return;
    const seconds = Number(link.dataset.videoStart);
    const target = new URL(link.href);
    if (!Number.isSafeInteger(seconds) || seconds < 0 || target.origin !== origin ||
        target.pathname !== base.pathname || target.searchParams.get('t') !== String(seconds)) return;
    event.preventDefault();
    if (started && iframe.contentWindow) {
      iframe.contentWindow.postMessage(JSON.stringify({type:'player:setCurrentTime',data:{time:seconds}}), origin);
    } else {
      // The player is not running yet: load the official start-time parameter.
      // No automatic playback or advertising bypass.
      started = false;
      iframe.src = target.href;
    }
    iframe.parentElement.scrollIntoView({block:'start',behavior:'instant'});
  });
})();
