/* Native HTMLAudioElement playback, with waveform peaks derived from original MP3 bytes. */
(() => {
  'use strict';
  const roots = [...document.querySelectorAll('.history-audio[data-year]')];
  if (!roots.length) return;
  const audios = roots.map(root => root.querySelector('audio'));
  const NS = 'http://www.w3.org/2000/svg';
  let active = null;
  let generation = 0;
  const time = seconds => {
    if (!Number.isFinite(seconds)) return '–:––';
    const whole = Math.max(0, Math.floor(seconds));
    return Math.floor(whole / 60) + ':' + String(whole % 60).padStart(2, '0');
  };
  function pathFor(peaks) {
    return peaks.map((value, i) => {
      const x = (i + .5) * 512 / peaks.length;
      const amp = Math.max(.5, value * 18);
      return 'M' + x.toFixed(2) + ' ' + (22-amp).toFixed(2) + 'V' + (22+amp).toFixed(2);
    }).join(' ');
  }
  for (const audio of audios) {
    audio.addEventListener('play', () => {
      for (const other of audios) if (other !== audio && !other.paused) other.pause();
      active = audio;
    });
  }
  function enhance(root, row) {
    const year = root.dataset.year;
    const audio = root.querySelector('audio');
    if (!row || row.file !== year + '.mp3' || !Array.isArray(row.peaks) || row.peaks.length !== 256 ||
        !row.peaks.every(v => Number.isFinite(v) && v >= 0 && v <= 1) ||
        !Number.isFinite(row.duration) || row.duration <= 0) return;
    const panel = document.createElement('div');
    panel.className = 'history-player';
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'history-player-button';
    const wave = document.createElement('div'); wave.className = 'history-wave';
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 512 44'); svg.setAttribute('preserveAspectRatio', 'none');
    svg.setAttribute('aria-hidden', 'true');
    const clipId = 'history-wave-clip-' + year;
    const defs = document.createElementNS(NS,'defs');
    const clip = document.createElementNS(NS,'clipPath'); clip.id = clipId;
    const rect = document.createElementNS(NS,'rect'); rect.setAttribute('width','0'); rect.setAttribute('height','44');
    clip.append(rect); defs.append(clip); svg.append(defs);
    const shape = pathFor(row.peaks);
    for (const [cls, clipped] of [['history-wave-base',false],['history-wave-progress',true]]) {
      const p = document.createElementNS(NS,'path');
      p.setAttribute('class', cls); p.setAttribute('d',shape); p.setAttribute('fill','none');
      p.setAttribute('stroke-width','1.25'); p.setAttribute('stroke-linecap','round');
      if (clipped) p.setAttribute('clip-path','url(#'+clipId+')');
      svg.append(p);
    }
    const cursor = document.createElementNS(NS,'line'); cursor.setAttribute('class','history-wave-cursor');
    cursor.setAttribute('x1','0');cursor.setAttribute('x2','0');cursor.setAttribute('y1','2');cursor.setAttribute('y2','42');svg.append(cursor);
    const seek = document.createElement('input'); seek.type='range'; seek.min='0'; seek.max='1000'; seek.step='1'; seek.value='0';
    seek.setAttribute('aria-label','Позиция аудиозаписи за '+year+' год');
    wave.append(svg, seek);
    const clock = document.createElement('span'); clock.className='history-player-time';
    const error = document.createElement('p'); error.className='history-player-error';error.hidden=true;error.setAttribute('role','status');
    panel.append(button,wave,clock,error); root.append(panel);
    let frame = 0, pendingSeek = null, renderedPlaying = null;
    const duration = () => Number.isFinite(audio.duration) && audio.duration>0 ? audio.duration : row.duration;
    function draw() {
      const total=duration(), current=pendingSeek!==null ? pendingSeek*total : audio.currentTime;
      const ratio=Math.max(0,Math.min(1,current/total || 0));
      seek.value=String(Math.round(ratio*1000));
      seek.setAttribute('aria-valuetext',time(current)+' из '+time(total));
      rect.setAttribute('width',String(ratio*512));
      cursor.setAttribute('x1',String(ratio*512));cursor.setAttribute('x2',String(ratio*512));
      clock.textContent=time(current)+' / '+time(total);
    }
    function loop() {
      draw();
      if (!audio.paused && !audio.ended) frame=requestAnimationFrame(loop);
    }
    function sync() {
      const playing=!audio.paused && !audio.ended;
      if (renderedPlaying !== playing) {
        renderedPlaying = playing;
        button.setAttribute('aria-label',(playing?'Пауза':'Воспроизвести')+' аудиозапись за '+year+' год');
      button.innerHTML=playing?'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM14 5h4v14h-4z"/></svg>':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l12-7z"/></svg>';
      }
      cancelAnimationFrame(frame); if(playing) loop(); else draw();
    }
    function failure() {
      error.hidden=false;error.replaceChildren(document.createTextNode('Не удалось воспроизвести запись. '));
      const link=document.createElement('a');link.href=audio.getAttribute('src');link.textContent='Открыть MP3';error.append(link);
      sync();
    }
    button.addEventListener('click',async()=>{
      if (!audio.paused) { generation++; audio.pause(); sync(); return; }
      const ticket=++generation;
      for (const other of audios) if(other!==audio) other.pause();
      error.hidden=true;
      try {
        if(audio.ended)audio.currentTime=0;
        await audio.play();
        if(ticket!==generation){audio.pause();return;}
        active=audio;
      } catch(e) { if(ticket===generation) failure(); }
    });
    seek.addEventListener('input',()=>{
      const ratio=Number(seek.value)/1000;
      if(Number.isFinite(audio.duration)&&audio.duration>0){pendingSeek=null;audio.currentTime=ratio*audio.duration;}
      else {pendingSeek=ratio;audio.load();}
      draw();
    });
    audio.addEventListener('loadedmetadata',()=>{if(pendingSeek!==null){audio.currentTime=pendingSeek*audio.duration;pendingSeek=null;}draw();});
    for(const name of ['play','pause','ended','timeupdate','durationchange','seeked']) audio.addEventListener(name,sync);
    audio.addEventListener('error',failure);
    audio.hidden=true;sync();
  }
  fetch('assets/history-audio/manifest.json',{credentials:'same-origin'})
    .then(r=>{if(!r.ok)throw Error('Waveform unavailable');return r.json();})
    .then(data=>{if(data.schema!==1||!Array.isArray(data.tracks))return;const byYear=new Map(data.tracks.map(row=>[String(row.year),row]));for(const root of roots)enhance(root,byYear.get(root.dataset.year));})
    .catch(()=>{/* Native controls remain usable if peaks cannot be loaded. */});
  window.addEventListener('pagehide',()=>{generation++;for(const audio of audios)audio.pause();});
})();
