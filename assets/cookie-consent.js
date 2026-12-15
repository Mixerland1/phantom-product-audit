/* Единый выбор cookie и внешнего контента МДИС. */
(function(){
  'use strict';
  const KEY='mdis-privacy-choice', VERSION=1, TTL=365*24*60*60*1000;
  let record=null, failed=false, expiryTimer;
  const valid=(r,now=Date.now())=>r&&r.version===VERSION&&Number.isSafeInteger(r.decidedAt)&&r.decidedAt<=now&&r.expiresAt===r.decidedAt+TTL&&now<r.expiresAt&&typeof r.video==='boolean'&&typeof r.map==='boolean';
  function read(){
    if(failed)return null;
    try{return JSON.parse(localStorage.getItem(KEY))}catch(e){failed=true;return null}
  }
  function allowed(category){return !!(!failed&&valid(record)&&['video','map'].includes(category)&&record[category])}
  let banner,dialog,video,map,notice,dialogNotice,opener,openedRecord;
  function refresh(){
    const next=read(); record=valid(next)?next:null;
    if(banner)banner.hidden=!!record;
    clearTimeout(expiryTimer);
    if(record)expiryTimer=setTimeout(refresh,Math.min(record.expiresAt-Date.now()+1,2147483647));
    document.querySelectorAll('[data-mdis-video]').forEach(frame=>{
      const src=frame.dataset.mdisVideo;
      if(allowed('video')){
        if(!frame.hasAttribute('src'))frame.setAttribute('src',src);
      }else if(frame.hasAttribute('src'))frame.removeAttribute('src');
      frame.hidden=!allowed('video');
      const placeholder=frame.previousElementSibling;
      if(placeholder?.classList.contains('mdis-privacy-placeholder'))placeholder.hidden=allowed('video');
    });
    const mapRoot=document.querySelector('#office-map .office-local-map');
    if(mapRoot){
      mapRoot.hidden=!allowed('map');
      const placeholder=document.querySelector('#office-map .mdis-privacy-placeholder');
      if(placeholder)placeholder.hidden=allowed('map');
    }
    window.dispatchEvent(new Event('mdis-privacy-change'));
  }
  function save(v,m){
    const now=Date.now(), next={version:VERSION,decidedAt:now,expiresAt:now+TTL,video:v,map:m};
    try{
      localStorage.setItem(KEY,JSON.stringify(next));
      if(localStorage.getItem(KEY)!==JSON.stringify(next))throw Error('choice mismatch');
      failed=false;refresh();if(!record)throw Error('choice unavailable');notice.textContent=dialogNotice.textContent='';return true;
    }catch(e){
      failed=true;try{localStorage.removeItem(KEY)}catch(_){}
      refresh();
      notice.textContent=dialogNotice.textContent='Не удалось сохранить выбор. Внешний контент отключён в этой вкладке. Можно очистить данные сайта в настройках браузера.';
      return false;
    }
  }
  function open(event){
    opener=event?.currentTarget||document.activeElement;
    refresh(); openedRecord=JSON.stringify(record);
    video.checked=allowed('video');map.checked=allowed('map');
    dialogNotice.textContent=failed?'Хранилище недоступно. Внешний контент отключён.':'';
    if(!dialog.open)dialog.showModal();
  }
  window.MDISPrivacy=Object.freeze({allowed,open});
  const style=document.createElement('link');style.rel='stylesheet';style.href='assets/cookie-consent.css?v=20261215-consent-v1';document.head.append(style);
  function init(){
    banner=document.createElement('section');banner.className='mdis-cookie-banner';banner.hidden=true;
    banner.setAttribute('aria-label','Управление cookie');
    banner.innerHTML='<p>Мы используем cookie и&nbsp;локальные хранилища для&nbsp;работы сайта. Внешние видео и&nbsp;карта загружаются только с&nbsp;вашего согласия. <a href="cookie-policy.html">Политика cookie</a></p><div class="mdis-cookie-actions"><button type="button" data-choice="all">Все cookie</button><button type="button" data-choice="necessary">Только необходимые</button><button type="button" class="mdis-cookie-gear" aria-label="Настройки cookie" title="Настройки cookie"><span aria-hidden="true">⚙</span></button></div><p class="mdis-cookie-status" role="status"></p>';
    const main=document.querySelector('main');
    if(main)main.before(banner);else document.body.prepend(banner);
    dialog=document.createElement('dialog');dialog.className='mdis-cookie-dialog';dialog.setAttribute('aria-labelledby','mdis-cookie-heading');
    dialog.innerHTML='<form><div class="mdis-cookie-head"><h2 id="mdis-cookie-heading">Настройки cookie</h2><button type="button" data-close aria-label="Закрыть настройки">×</button></div><p>Выберите, какие внешние сервисы разрешить. Они могут получать IP-адрес и&nbsp;технические сведения браузера.</p><div class="mdis-cookie-options"><label><input type="checkbox" checked disabled><span><strong>Необходимые</strong><small>Работа сайта, сохранение выбора, выбранной темы и&nbsp;показа интро.</small></span></label><label><input type="checkbox" name="video"><span><strong>Внешние видео (Rutube)</strong><small>Загрузка встроенных видеоплееров.</small></span></label><label><input type="checkbox" name="map"><span><strong>Внешняя карта (OpenStreetMap)</strong><small>Загрузка картографических изображений на&nbsp;странице контактов.</small></span></label></div><p><a href="cookie-policy.html">Политика cookie</a> · <a href="privacy-policy.html">Политика конфиденциальности</a></p><p class="mdis-cookie-status" role="status"></p><div class="mdis-cookie-actions"><button type="submit">Сохранить выбор</button><button type="button" data-revoke>Только необходимые</button></div></form>';
    document.body.append(dialog);
    notice=banner.querySelector('[role=status]');dialogNotice=dialog.querySelector('[role=status]');
    video=dialog.querySelector('[name=video]');map=dialog.querySelector('[name=map]');
    const gear=banner.querySelector('.mdis-cookie-gear');
    gear.addEventListener('click',open);
    banner.querySelector('[data-choice=all]').onclick=()=>save(true,true);
    banner.querySelector('[data-choice=necessary]').onclick=()=>save(false,false);
    dialog.querySelector('[data-close]').onclick=()=>dialog.close();
    dialog.querySelector('[data-revoke]').onclick=()=>{if(save(false,false))dialog.close()};
    dialog.querySelector('form').onsubmit=e=>{
      e.preventDefault();refresh();
      if((video.checked||map.checked)&&openedRecord!==JSON.stringify(record)){
        dialogNotice.textContent='Выбор изменился. Откройте настройки снова.';return;
      }
      if(save(video.checked,map.checked))dialog.close();
    };
    dialog.addEventListener('close',()=>{if(opener?.isConnected&&!opener.closest('[hidden]'))opener.focus();else document.querySelector('.mdis-cookie-footer')?.focus()});
    const legal=document.querySelector('.footer-legal');
    if(legal){const b=document.createElement('button');b.type='button';b.className='mdis-cookie-footer';b.textContent='Настройки cookie';b.onclick=open;legal.append(b)}
    document.querySelectorAll('[data-open-cookie-settings]').forEach(b=>b.addEventListener('click',open));
    window.addEventListener('storage',e=>{if(e.key===KEY||e.key===null)refresh()});
    window.addEventListener('pageshow',refresh);
    document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
    refresh();
  }
  record=read();if(!valid(record))record=null;
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
