(()=>{
  const brand=document.querySelector('.header .brand');
  if(brand){
    brand.setAttribute('aria-label','Фантом');
    brand.innerHTML='<img class="brand-logo-light" src="assets/logos/phantom-black.svg" alt="Фантом"><img class="brand-logo-dark" src="assets/logos/phantom.svg" alt="">';
  }

  const hero=document.querySelector('.hero')||(/\/support-consent\.html$/.test(location.pathname)?document.querySelector('.legal-head'):null);
  const sectionLink=document.querySelector('.hero .crumb a[href*="electroenergetika"]');
  const drilldownPage=/\/attestation-fsk-ees\.html$/.test(location.pathname);
  if(drilldownPage&&hero&&sectionLink&&!document.querySelector('.context-nav')){
    const contextNav=document.createElement('nav');
    contextNav.className='context-nav';
    contextNav.setAttribute('aria-label','Навигация по разделу');
    const source=decodeURIComponent(location.pathname).includes('/макеты/');
    contextNav.innerHTML=`<div class="wrap"><a href="${source?'03_Готовый_вариант_Электроэнергетика.html':'electroenergetika.html'}" aria-label="Вернуться к решению «Электроэнергетика»"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 7 4 12l5 5M4 12h9a6 6 0 0 1 6 6"/></svg><span>Электроэнергетика</span></a></div>`;
    hero.insertAdjacentElement('afterend',contextNav);
  }
  const source=decodeURIComponent(location.pathname).includes('/макеты/');
  const pathname=decodeURIComponent(location.pathname);
  const homePath=source?'../публикация/предпросмотр_руководство/phantom-home.html':'phantom-home.html';
  const isCrmProduct=source
    ?pathname.endsWith('/02_Готовый_вариант_Интеграция_Фантом_и_1С_CRM.html')
    :pathname==='/'||pathname.endsWith('/index.html');
  // Product cycle: catalog is the hub; Granulex external.
  const productPages=[
    {path:'phantom-boards.html',name:'Интерфейсные платы'},
    {path:'phantom-cross.html',name:'Phantom Cross'},
    {path:'phantom-active.html',name:'Phantom Active'},
    {path:'stantsiya-zapisi.html',name:'Станция записи'},
    {path:source?'11_Готовый_вариант_Авиатон.html':'aviaton.html',name:'Авиатон'},
    {path:'pultex.html',name:'PultEx'}
  ];
  const servicePages=[
    {path:'services.html',name:'Все услуги'},
    {path:'personal-solutions.html',name:'Индивидуальная разработка'},
    {path:'modernization.html',name:'Комплексная модернизация'},
    {path:'training.html',name:'Обучение'}
  ];
  // Corporate cycle: hub followed by the current Company dropdown entries.
  const companyPages=[
    {path:'company.html',name:'О компании'},
    {path:'clients.html',name:'Наши клиенты'},
    {path:'requisites.html',name:'Реквизиты'},
    {path:'contacts.html',name:'Контакты'},
    {path:'partners.html',name:'Партнёры'},
    {path:'rewards.html',name:'Награды'},
    {path:'history.html',name:'История МДИС'}
  ];
  // Technical modules are linked beneath Phantom Cross, without expanding the global product dropdown.
  const technicalPages=[
    {path:'phantom-cross.html',name:'Phantom Cross 5.5'},
    {path:'phantom-monitoring.html',name:'Мониторинг Фантом'},
    {path:'phantom-asr.html',name:'ASR – переговоры в тексте'}
  ];
  // Support follows the five header categories; expand documentation in hub-card order.
  // The consent document is a child of the contact task, not a separate carousel item.
  const documentationPages=[
    {path:'support.html#generations',name:'Документация по продуктам'},
    {path:'support-phantom-cross.html',name:'Документация Phantom Cross 5.5'},
    {path:'support-phantom-4.html',name:'Документация Phantom 4'},
    {path:'support-phantom-active.html',name:'Документация Phantom Active'},
    {path:'support-phantom-2.html',name:'Документация Phantom 2'},
    {path:'support-phantom-ultra.html',name:'Документация Phantom Ultra'},
    {path:'support-stantsiya-zapisi.html',name:'Документация станции записи'},
    {path:'support.html#contact',name:'Обращение в поддержку'},
    {path:'faq.html',name:'Частые вопросы'},
    {path:'certificates.html',name:'Сертификаты и лицензии'},
    {path:'connection-schemes.html',name:'Схемы подключения'}
  ];
  const supportHub=/\/support\.html$/.test(pathname);
  const supportConsent=/\/support-consent\.html$/.test(pathname);
  const supportPosition=()=>supportHub?(location.hash==='#contact'?7:0):(supportConsent?7:documentationPages.findIndex(page=>pathname.endsWith('/'+page.path)));
  const solutionPages=[
    {path:'solutions.html',name:'Все решения'},
    {path:'atom-energy.html',name:'Атомная энергетика'},
    {path:source?'03_Готовый_вариант_Электроэнергетика.html':'electroenergetika.html',name:'Электроэнергетика'},
    {path:'industrial.html',name:'Промышленные предприятия'},
    {path:'commercial.html',name:'Коммерческие предприятия'},
    {path:source?'10_Готовый_вариант_Авиация_и_транспорт.html':'aviation-transport.html',name:'Авиация и\u00a0транспорт'},
    {path:'government.html',name:'Госструктуры'},
    {path:'financial.html',name:'Финансовые организации'},
    {path:'auto-dealers.html',name:'Автосалоны'},
    {path:'telephone-recording.html',name:'Запись телефонных переговоров'},
    {path:'dispatcher-recording.html',name:'Запись диспетчерских переговоров'},
    {path:'ip-telephony.html',name:'Запись IP\u2011телефонии'},
    {path:source?'05_Готовый_вариант_Селективная_запись.html':'selective-recording.html',name:'Селективная запись'},
    {path:source?'02_Готовый_вариант_Интеграция_Фантом_и_1С_CRM.html':'index.html',name:'Интеграция с\u00a01С:CRM'}
  ];
  const solutionIndex=isCrmProduct?solutionPages.length-1:solutionPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const productIndex=productPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const serviceIndex=source?-1:servicePages.findIndex(page=>pathname.endsWith('/'+page.path));
  const companyIndex=source?-1:companyPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const technicalIndex=source?-1:technicalPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const documentationIndex=supportPosition();
  const isTechnical=technicalIndex>0; // Cross itself retains its standard product-menu neighbors.
  const isDocumentation=documentationIndex!==-1;
  const isProduct=productIndex!==-1;
  const isSolution=solutionIndex!==-1;
  const isService=serviceIndex!==-1;
  const isCompany=companyIndex!==-1;
  if(hero&&(isCompany||isDocumentation||isTechnical||isProduct||isSolution||isService)&&!document.querySelector('.solutions-switcher')&&!document.querySelector('.product-switcher')){
    const pages=isCompany?companyPages:(isDocumentation?documentationPages:(isTechnical?technicalPages:(isProduct?productPages:(isSolution?solutionPages:servicePages))));
    const currentIndex=isCompany?companyIndex:(isDocumentation?documentationIndex:(isTechnical?technicalIndex:(isProduct?productIndex:(isSolution?solutionIndex:serviceIndex))));
    const navigationName=isCompany?'Переход между разделами компании':(isDocumentation?'Переход между разделами поддержки':(isTechnical?'Переход между техническими модулями':(isProduct?'Переход между продуктами':(isSolution?'Переход между решениями':'Переход между услугами'))));
    const previousName=isCompany?'Предыдущий раздел компании':(isDocumentation?'Предыдущий раздел поддержки':(isTechnical?'Предыдущий модуль':(isProduct?'Предыдущий продукт':(isSolution?'Предыдущее решение':'Предыдущая услуга'))));
    const nextName=isCompany?'Следующий раздел компании':(isDocumentation?'Следующий раздел поддержки':(isTechnical?'Следующий модуль':(isProduct?'Следующий продукт':(isSolution?'Следующее решение':'Следующая услуга'))));
    const allLabel=isCompany?'О компании':(isDocumentation?'Техническая поддержка':((isTechnical||isProduct)?'Все продукты':(isSolution?'Все решения':'Все услуги')));
    const allLink=isCompany?'company.html':(isDocumentation?'support.html':((isTechnical||isProduct)?(source?homePath+'#products':'phantom-catalog.html'):(isSolution?'solutions.html':'services.html')));
    // The services hub is the permanent central link, not a duplicate neighbour.
    // Cycle the three actual services independently; the hub retains its own switcher.
    const pageAt=offset=>{
      if(isDocumentation)return documentationPages[(supportPosition()+offset+documentationPages.length)%documentationPages.length];
      if(isService&&serviceIndex>0){
        const detailPages=servicePages.slice(1);
        return detailPages[(serviceIndex-1+offset+detailPages.length)%detailPages.length];
      }
      if(isSolution&&solutionIndex>0){
        const detailPages=solutionPages.slice(1);
        return detailPages[(solutionIndex-1+offset+detailPages.length)%detailPages.length];
      }
      return pages[(currentIndex+offset+pages.length)%pages.length];
    };
    const switcher=document.createElement('nav');
    switcher.className='solutions-switcher';
    switcher.setAttribute('aria-label',navigationName);
    switcher.innerHTML=`<div class="wrap"><div class="solutions-switcher-layout"><a class="solutions-switcher-neighbor solutions-switcher-neighbor--previous" href="${pageAt(-1).path}">${pageAt(-1).name}</a><div class="solutions-switcher-toolbar"><button class="solutions-switcher-control" type="button" aria-label="${previousName}" title="${previousName}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button><a class="solutions-switcher-label" href="${allLink}">${allLabel}</a><button class="solutions-switcher-control" type="button" aria-label="${nextName}" title="${nextName}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></div><a class="solutions-switcher-neighbor solutions-switcher-neighbor--next" href="${pageAt(1).path}">${pageAt(1).name}</a></div></div>`;
    const [previous,next]=switcher.querySelectorAll('.solutions-switcher-control');
    previous.setAttribute('aria-label',`${previousName}: ${pageAt(-1).name}`);
    previous.title=`${previousName}: ${pageAt(-1).name}`;
    next.setAttribute('aria-label',`${nextName}: ${pageAt(1).name}`);
    next.title=`${nextName}: ${pageAt(1).name}`;
    previous.addEventListener('click',()=>{window.location.href=pageAt(-1).path});
    next.addEventListener('click',()=>{window.location.href=pageAt(1).path});
    if(isDocumentation){
      document.documentElement.classList.add('support-context-page');
      switcher.classList.add('support-context-switcher');
      const syncSupportNeighbors=()=>{
        for(const [offset,control,name,selector] of [[-1,previous,previousName,'.solutions-switcher-neighbor--previous'],[1,next,nextName,'.solutions-switcher-neighbor--next']]){
          const target=pageAt(offset);
          const link=switcher.querySelector(selector);
          link.href=target.path;link.textContent=target.name;
          control.setAttribute('aria-label',name+': '+target.name);control.title=name+': '+target.name;
        }
      };
      if(supportHub)window.addEventListener('hashchange',syncSupportNeighbors);
      syncSupportNeighbors();
      if(typeof ResizeObserver==='function')new ResizeObserver(()=>document.documentElement.style.setProperty('--support-strip-height',switcher.getBoundingClientRect().height+'px')).observe(switcher);
    }
    hero.insertAdjacentElement('afterend',switcher);
  }

  // News is a top-level destination, not part of the Company dropdown.
  // Its local switcher points to actual news items on this hub, not to missing article pages.
  const isNewsHub=!source&&/\/news\.html$/.test(pathname);
  if(isNewsHub&&hero&&!document.querySelector('.solutions-switcher')){
    const switcher=document.createElement('nav');
    switcher.className='solutions-switcher';
    switcher.setAttribute('aria-label','Навигация по новостям');
    switcher.innerHTML='<div class="wrap"><div class="solutions-switcher-layout">'
      +'<a class="solutions-switcher-neighbor solutions-switcher-neighbor--previous" href="#news-cross">Phantom Cross 5.5</a>'
      +'<div class="solutions-switcher-toolbar">'
      +'<button class="solutions-switcher-control" type="button" aria-label="Последняя новость: Phantom Cross 5.5"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button>'
      +'<a class="solutions-switcher-label" href="#updates">Все новости</a>'
      +'<button class="solutions-switcher-control" type="button" aria-label="Первая новость: распознавание речи"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>'
      +'</div><a class="solutions-switcher-neighbor solutions-switcher-neighbor--next" href="#news-asr">Распознавание речи</a></div></div>';
    const controls=switcher.querySelectorAll('.solutions-switcher-control');
    controls[0].addEventListener('click',()=>{location.hash='news-cross'});
    controls[1].addEventListener('click',()=>{location.hash='news-asr'});
    hero.insertAdjacentElement('afterend',switcher);
  }


  // Articles and customer letters are child sections, not new top-level nav items.
  const extraContext=!source&&/\/(?:articles|reviews)\.html$/.test(pathname);
  if(extraContext&&hero&&!document.querySelector('.solutions-switcher')){
    const isArticles=/\/articles\.html$/.test(pathname);
    const previous=isArticles?{href:'news.html',label:'Новости МДИС'}:{href:'clients.html',label:'Наши клиенты'};
    const next=isArticles?{href:'#archive',label:'Архив статей'}:{href:'#letters',label:'Письма клиентов'};
    const hub=isArticles?{href:'news.html',label:'Новости и статьи'}:{href:'clients.html',label:'Все клиенты'};
    const switcher=document.createElement('nav');
    switcher.className='solutions-switcher';
    switcher.setAttribute('aria-label',isArticles?'Навигация по статьям':'Навигация по отзывам клиентов');
    switcher.innerHTML=`<div class="wrap"><div class="solutions-switcher-layout">
      <a class="solutions-switcher-neighbor solutions-switcher-neighbor--previous" href="${previous.href}">${previous.label}</a>
      <div class="solutions-switcher-toolbar">
        <button class="solutions-switcher-control" type="button" aria-label="Предыдущий раздел: ${previous.label}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button>
        <a class="solutions-switcher-label" href="${hub.href}">${hub.label}</a>
        <button class="solutions-switcher-control" type="button" aria-label="Следующий раздел: ${next.label}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
      </div><a class="solutions-switcher-neighbor solutions-switcher-neighbor--next" href="${next.href}">${next.label}</a>
      </div></div>`;
    const controls=switcher.querySelectorAll('.solutions-switcher-control');
    controls[0].addEventListener('click',()=>{location.href=previous.href});
    controls[1].addEventListener('click',()=>{location.href=next.href});
    hero.insertAdjacentElement('afterend',switcher);
  }

  if((document.querySelector('.context-nav')||document.querySelector('.solutions-switcher'))&&!document.getElementById('context-nav-style')){
    const style=document.createElement('style');
    style.id='context-nav-style';
    style.textContent='.context-nav,.solutions-switcher{position:sticky;top:var(--site-header-height,64px);z-index:25;border-block:1px solid var(--line);background:var(--paper);box-shadow:0 10px 24px #2633470b}.context-nav .wrap{display:flex;align-items:center;min-height:58px}.context-nav a{display:inline-flex;align-items:center;gap:14px;color:var(--muted);font-size:10px;font-weight:900;letter-spacing:.13em;line-height:1;text-decoration:none;text-transform:uppercase}.context-nav a svg{display:grid;place-items:center;flex:0 0 42px;width:42px;height:42px;padding:10px;border:1px solid var(--line);border-radius:50%;background:var(--paper);box-shadow:0 7px 16px #26334714;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:1.8;transition:transform .18s,border-color .18s,background .18s,color .18s,box-shadow .18s}.context-nav a:hover,.context-nav a:focus-visible{color:var(--red);outline:none}.context-nav a:hover svg,.context-nav a:focus-visible svg{border-color:var(--red);background:var(--red);color:#fff;box-shadow:0 10px 22px #e30f2d30;transform:translateX(-2px)}.solutions-switcher .wrap{display:flex;align-items:center;min-height:58px}.solutions-switcher-layout{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;width:100%;gap:18px}.solutions-switcher-toolbar{display:flex;align-items:center;gap:14px}.solutions-switcher-neighbor{overflow:hidden;color:var(--muted);font-size:10px;font-weight:900;letter-spacing:.1em;line-height:1.15;text-decoration:none;text-transform:uppercase;white-space:nowrap;text-overflow:ellipsis}.solutions-switcher-neighbor--previous{justify-self:end;text-align:right}.solutions-switcher-neighbor--next{justify-self:start;text-align:left}.solutions-switcher-neighbor:hover,.solutions-switcher-neighbor:focus-visible,.solutions-switcher-label:hover,.solutions-switcher-label:focus-visible{color:var(--red);outline:none}.solutions-switcher-label{min-width:118px;color:var(--muted);font-size:10px;font-weight:900;letter-spacing:.13em;line-height:1;text-align:center;text-decoration:none;text-transform:uppercase}.solutions-switcher-control{display:grid;place-items:center;width:42px;height:42px;padding:0;border:1px solid var(--line);border-radius:50%;background:var(--paper);color:var(--ink);box-shadow:0 7px 16px #26334714;cursor:pointer;transition:transform .18s,border-color .18s,background .18s,color .18s}.solutions-switcher-control svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:1.8}.solutions-switcher-control:hover,.solutions-switcher-control:focus-visible{border-color:var(--red);background:var(--red);color:#fff;box-shadow:0 10px 22px #e30f2d30;outline:none}.solutions-switcher-control:first-child:hover,.solutions-switcher-control:first-child:focus-visible{transform:translateX(-2px)}.solutions-switcher-control:last-child:hover,.solutions-switcher-control:last-child:focus-visible{transform:translateX(2px)}@media(max-width:700px){.solutions-switcher-layout{gap:9px}.solutions-switcher-toolbar{gap:8px}.solutions-switcher-label{min-width:92px;font-size:9px}.solutions-switcher-neighbor{font-size:9px;letter-spacing:.07em}}@media(max-width:480px){.solutions-switcher .wrap{min-height:88px}.solutions-switcher-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:auto auto;gap:10px 12px;padding:10px 0}.solutions-switcher-toolbar{grid-column:1/-1;grid-row:1;justify-self:center}.solutions-switcher-neighbor{display:block;max-width:100%;overflow-wrap:anywhere;white-space:normal;font-size:9px;line-height:1.3}.solutions-switcher-neighbor--previous{grid-column:1;grid-row:2;justify-self:start;text-align:left}.solutions-switcher-neighbor--next{grid-column:2;grid-row:2;justify-self:end;text-align:right}}';
    style.textContent+='html.support-context-page main :is(section[id],article[id],div[id],nav[id],a[id],h2[id],h3[id]):not(.hero *){scroll-margin-top:calc(var(--site-header-height,64px) + var(--support-strip-height,60px) + 18px)}.support-context-switcher .solutions-switcher-neighbor{white-space:normal;overflow-wrap:anywhere;line-height:1.3}.support-context-switcher .solutions-switcher-control:focus-visible,.support-context-switcher a:focus-visible{outline:2px solid var(--red);outline-offset:3px}@media(max-width:480px){html.support-context-page{--support-strip-height:90px}}';
    document.head.appendChild(style);
  }

  const footer=document.querySelector('.footer');
  if(!footer)return;
  footer.id='site-footer';

  footer.innerHTML=`
    <div class="footer-logo-band"><div class="wrap"><div class="footer-logos" aria-label="Партнёры МДИС">
      <a href="company.html" aria-label="МДИС — о компании"><img src="assets/logos/mdis.svg" alt="МДИС"></a>
      <a href="${homePath}" aria-label="Фантом"><img class="footer-phantom-light" src="assets/logos/phantom-black.svg" alt="Фантом"><img class="footer-phantom-dark" src="assets/logos/phantom.svg" alt=""></a>
      <a href="https://granulex.ru/" target="_blank" rel="noopener" aria-label="Granulex"><img src="assets/logos/granulex.svg" alt="Granulex"></a>
      <a class="footer-pultex" href="https://pultex.pro/" target="_blank" rel="noopener" aria-label="PultEx"><img class="footer-pultex-color" src="assets/logos/pultex.svg" alt="PultEx"><img class="footer-pultex-white" src="assets/logos/pultex-white.svg" alt=""></a>
    </div></div></div>
    <div class="footer-contact-zone">
      <div class="footer-map" aria-hidden="true"><img src="assets/map2.0b139232.webp" alt="" loading="lazy" decoding="async"><div class="footer-pin"><i></i><i></i><i></i><b></b></div></div>
      <div class="wrap footer-in footer-next">
      <div class="footer-details"><b>ООО «МДИС»</b><address>123022, Россия, г. Москва, ул. 1905 года, д. 7, стр. 1</address><a class="footer-directions-link" href="contacts.html">Контакты и&nbsp;схема проезда</a><a class="footer-general-phone" href="tel:+74957833379">+7 (495) 783-33-79</a></div>
      <div class="footer-channel"><b>Отдел продаж</b><a href="mailto:sales@mdis.ru">sales@mdis.ru</a></div>
      <div class="footer-channel footer-support"><b>Техническая поддержка</b><a href="mailto:support@mdis.ru">support@mdis.ru</a><span class="footer-legal"><a href="privacy-policy.html">Конфиденциальность</a><a href="cookie-policy.html">Cookie</a></span></div>
      </div>
    </div>`;

  const setTheme=()=>{
    const color=getComputedStyle(footer).backgroundColor.match(/\d+/g);
    if(!color)return;
    const [r,g,b]=color.map(Number);
    const dark=(r*299+g*587+b*114)/1000<145;
    footer.classList.toggle('footer--dark',dark);
    const mdisLogo=footer.querySelector('.footer-logo-band .footer-logos a:first-child img');
    if(mdisLogo){
      const source=dark?'assets/logos/mdis-dark.svg':'assets/logos/mdis.svg';
      if(mdisLogo.getAttribute('src')!==source)mdisLogo.setAttribute('src',source);
    }
  };
  setTheme();
  new MutationObserver(()=>requestAnimationFrame(setTheme)).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme','class']});
})();
