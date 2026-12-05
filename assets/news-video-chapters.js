/* RUTUBE iframe API: https://rutube.ru/info/embed/ */
(() => {
  const iframe = document.querySelector('.publication-video iframe');
  const chapters = document.querySelector('.publication-chapters');
  if (!iframe || !chapters) return;
  const origin = 'https://rutube.ru';
  const base = new URL(iframe.src);
  if (base.origin !== origin || !/^\/play\/embed\/[a-f0-9]+\/$/.test(base.pathname)) return;
  let started = false;
  let pending = false;
  const command = (type, data = {}) => iframe.contentWindow?.postMessage(JSON.stringify({type,data}), origin);
  function enablePlaybackPermission() {
    const allow = (iframe.getAttribute('allow') || '').split(';').map(s=>s.trim()).filter(Boolean);
    if (!allow.includes('autoplay')) iframe.setAttribute('allow', [...allow,'autoplay'].join('; '));
  }
  window.addEventListener('message', event => {
    if (event.origin !== origin || event.source !== iframe.contentWindow) return;
    let message;
    try { message = typeof event.data === 'string' ? JSON.parse(event.data) : event.data; }
    catch (_) { return; }
    if (!message || typeof message !== 'object') return;
    if (message.type === 'player:playStart') { started = true; pending = false; }
    if (pending && (message.type === 'player:ready' || message.type === 'player:canPlay')) command('player:play');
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
    enablePlaybackPermission();
    pending = true;
    if (started && iframe.contentWindow) {
      command('player:setCurrentTime',{time:seconds});
      command('player:play');
    } else {
      // Only a deliberate chapter click can request autoplay, never page load.
      started = false;
      target.searchParams.set('autoplay','true');
      iframe.src = target.href;
    }
    iframe.parentElement.scrollIntoView({block:'start',behavior:'instant'});
  });
})();
