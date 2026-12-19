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
  // Product cycle follows the local product dropdown; Granulex external.
  const productPages=[
    {path:source?'07_Phantom_Pro_уровень_6.html':'phantom-pro-level-6.html',name:'Phantom Pro уровня 6'},
    {path:source?'06_Phantom_Pro_уровень_5.html':'phantom-pro-level-5.html',name:'Phantom Pro уровня 5'},
    {path:source?'08_Phantom_PC_2.html':'phantom-pc-2.html',name:'Phantom PC 2'},
    {path:'phantom-micro.html',name:'Phantom MICRO'},
    {path:source?'09_Фантом_Ультра.html':'phantom-ultra.html',name:'Phantom Ultra'},
    {path:'phantom-boards.html',name:'Интерфейсные платы'},
    {path:'phantom-cross.html',name:'Phantom Cross'},
    {path:'phantom-active.html',name:'Phantom Active'},
    {path:'phantom-monitoring.html',name:'Мониторинг Phantom'},
    {path:'phantom-asr.html',name:'ASR – переговоры в тексте'},
    {path:'stantsiya-zapisi.html',name:'Станция записи'},
    {path:source?'11_Готовый_вариант_Авиатон.html':'aviaton.html',name:'Авиатон'},
    {path:'pultex.html',name:'PultEx'}
  ];
  // Company follows the dropdown; contacts retain their own contextual links.
  const companyPages=[
    {path:'company.html',name:'О компании'},
    {path:'history.html',name:'История МДИС'},
    {path:'certificates.html',name:'Сертификаты и лицензии'},
    {path:'requisites.html',name:'Реквизиты'},
    {path:'clients.html',name:'Наши клиенты'},
    {path:'reviews.html',name:'Отзывы клиентов'},
    {path:'partners.html',name:'Партнёры'},
    {path:'rewards.html',name:'Награды'}
  ];
  const contactPages=[
    {path:'requisites.html',name:'Реквизиты'},
    {path:'contacts.html',name:'Контакты'},
    {path:'partners.html',name:'Партнёры'}
  ];
  const documentationPages=[
    {path:'support-phantom-cross.html',name:'Phantom Cross'},
    {path:'support-phantom-active.html',name:'Phantom Active'},
    {path:'support-phantom-4.html',name:'Phantom 4'},
    {path:'support-phantom-2.html',name:'Phantom 2'},
    {path:'support-phantom-ultra.html',name:'Phantom Ultra'},
    {path:'support-stantsiya-zapisi.html',name:'Станция записи'},
    {path:'connection-schemes.html',name:'Схемы подключения'}
  ];
  const supportPages=[
    {path:'faq.html',name:'Вопросы и ответы'},
    {path:'support.html',name:'Техническая поддержка'},
    {path:'support.html#contact',name:'Обращение в поддержку'},
    {path:'modernization.html',name:'Комплексная модернизация'},
    {path:'training.html',name:'Обучение'}
  ];
  const supportHub=/\/support\.html$/.test(pathname);
  const supportConsent=/\/support-consent\.html$/.test(pathname);
  const documentationIndex=documentationPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const supportIndex=supportConsent?2:supportHub?1:supportPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const supportPosition=()=>supportHub?(location.hash==='#contact'?2:1):supportIndex;
  const isContacts=!source&&/\/contacts\.html$/.test(pathname);
  const solutionPages=[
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
    {path:source?'02_Готовый_вариант_Интеграция_Фантом_и_1С_CRM.html':'index.html',name:'Интеграция с\u00a01С:CRM'},
    {path:'personal-solutions.html',name:'Индивидуальная разработка'}
  ];
  const solutionIndex=isCrmProduct?solutionPages.length-2:solutionPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const productIndex=productPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const companyIndex=source?-1:companyPages.findIndex(page=>pathname.endsWith('/'+page.path));
  const isDocumentation=documentationIndex!==-1;
  const isSupport=supportIndex!==-1;
  const isProduct=productIndex!==-1;
  const isSolution=solutionIndex!==-1;
  const isCompany=companyIndex!==-1||isContacts;
  // Canonical products use the very same context strip as Company. The old
  // product renderer is still loaded by historical page templates; consume its
  // output, retaining its additional sector destinations as normal links.
  const legacyProductStrip=isProduct&&document.querySelector('.product-switcher');
  if(legacyProductStrip&&hero){
    const relatedLinks=[...legacyProductStrip.querySelectorAll('.product-parent-link,.product-next-link')]
      .filter(link=>!link.getAttribute('href')?.endsWith('phantom-catalog.html'));
    if(relatedLinks.length){
      const related=document.createElement('nav');
      related.className='product-sector-links wrap';
      related.setAttribute('aria-label','Связанные отраслевые решения');
      for(const oldLink of relatedLinks){
        const link=document.createElement('a');
        link.href=oldLink.getAttribute('href');link.textContent=oldLink.textContent.trim();
        related.append(link);
      }
      const main=hero.parentElement;
      const request=main.querySelector(':scope > #request, :scope > #contact');
      if(request)request.before(related);else main.append(related);
    }
    legacyProductStrip.remove();
  }
  if(hero&&(isCompany||isDocumentation||isSupport||isProduct||isSolution)&&!document.querySelector('.solutions-switcher')&&!document.querySelector('.product-switcher')){
    const docsContext=()=>isDocumentation;
    const pagesFor=()=>isContacts?contactPages:isCompany?companyPages:docsContext()?documentationPages:isSupport?supportPages:isProduct?productPages:solutionPages;
    const indexFor=()=>isContacts?1:isCompany?companyIndex:docsContext()?documentationIndex:isSupport?supportPosition():isProduct?productIndex:solutionIndex;
    const context=()=>isCompany?['Переход между разделами компании','Предыдущий раздел компании','Следующий раздел компании',isContacts?'О компании':companyPages[companyIndex].name,isContacts?'company.html':companyPages[companyIndex].path]:docsContext()?['Переход между страницами документации','Предыдущий документ','Следующий документ','Документация','support-phantom-cross.html#documentation-menu']:isSupport?['Переход между разделами поддержки','Предыдущий раздел поддержки','Следующий раздел поддержки',supportPages[supportPosition()].name,supportPages[supportPosition()].path]:isProduct?['Переход между продуктами','Предыдущий продукт','Следующий продукт','Все продукты',source?homePath+'#products':'phantom-catalog.html']:['Переход между решениями','Предыдущее решение','Следующее решение','Решения',homePath+'#industries'];
    const [navigationName,previousName,nextName,allLabel,allLink]=context();
    const pageAt=offset=>{
      const pages=pagesFor(),currentIndex=indexFor();
      return pages[(currentIndex+offset+pages.length)%pages.length];
    };
    const switcher=document.createElement('nav');
    switcher.className='solutions-switcher';
    if(legacyProductStrip)switcher.id='product-navigation';
    switcher.setAttribute('aria-label',navigationName);
    switcher.innerHTML=`<div class="wrap"><div class="solutions-switcher-layout"><a class="solutions-switcher-neighbor solutions-switcher-neighbor--previous" href="${pageAt(-1).path}">${pageAt(-1).name}</a><div class="solutions-switcher-toolbar"><button class="solutions-switcher-control" type="button" aria-label="${previousName}" title="${previousName}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button><a class="solutions-switcher-label" href="${allLink}">${allLabel}</a><button class="solutions-switcher-control" type="button" aria-label="${nextName}" title="${nextName}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></div><a class="solutions-switcher-neighbor solutions-switcher-neighbor--next" href="${pageAt(1).path}">${pageAt(1).name}</a></div></div>`;
    if(isSolution){const hub=switcher.querySelector('.solutions-switcher-label');hub.dataset.openSiteMenu='Решения';hub.setAttribute('aria-label','Открыть меню решений');}
    const [previous,next]=switcher.querySelectorAll('.solutions-switcher-control');
    previous.setAttribute('aria-label',`${previousName}: ${pageAt(-1).name}`);
    previous.title=`${previousName}: ${pageAt(-1).name}`;
    next.setAttribute('aria-label',`${nextName}: ${pageAt(1).name}`);
    next.title=`${nextName}: ${pageAt(1).name}`;
    previous.addEventListener('click',()=>{window.location.href=pageAt(-1).path});
    next.addEventListener('click',()=>{window.location.href=pageAt(1).path});
    if(isDocumentation||isSupport||/\/certificates\.html$/.test(pathname)){
      document.documentElement.classList.add('support-context-page');
      switcher.classList.add('support-context-switcher');
      const syncSupportNeighbors=()=>{
        const [navLabel,prevLabel,nextLabel,hubLabel,hubHref]=context();
        switcher.setAttribute('aria-label',navLabel);
        const hub=switcher.querySelector('.solutions-switcher-label');
        hub.href=hubHref;hub.textContent=hubLabel;
        if(isDocumentation){hub.dataset.openSiteMenu='Документация';hub.setAttribute('aria-label','Открыть меню документации');}
        for(const [offset,control,name,selector] of [[-1,previous,prevLabel,'.solutions-switcher-neighbor--previous'],[1,next,nextLabel,'.solutions-switcher-neighbor--next']]){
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

  // Editorial hubs share the Publications group; preserve archive navigation and cross-links.
  const isNewsHub=!source&&/\/news\.html$/.test(pathname);
  if(isNewsHub&&hero&&!document.querySelector('.solutions-switcher')){
    const switcher=document.createElement('nav');
    switcher.className='solutions-switcher';
    switcher.setAttribute('aria-label','Навигация по новостям');
    switcher.innerHTML='<div class="wrap"><div class="solutions-switcher-layout">'
      +'<a class="solutions-switcher-neighbor solutions-switcher-neighbor--previous" href="#news-cross">Phantom Cross 5.5</a>'
      +'<div class="solutions-switcher-toolbar">'
      +'<button class="solutions-switcher-control" type="button" aria-label="Последняя новость: Phantom Cross 5.5"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button>'
      +'<a class="solutions-switcher-label" href="#updates">Все новости</a>'
      +'<button class="solutions-switcher-control" type="button" aria-label="Следующий раздел: Статьи"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>'
      +'</div><a class="solutions-switcher-neighbor solutions-switcher-neighbor--next" href="articles.html">Статьи</a></div></div>';
    const controls=switcher.querySelectorAll('.solutions-switcher-control');
    controls[0].addEventListener('click',()=>{location.hash='news-cross'});
    controls[1].addEventListener('click',()=>{location.href='articles.html'});
    hero.insertAdjacentElement('afterend',switcher);
  }


  // Articles retain their editorial context navigation.
  const extraContext=!source&&/\/(?:articles|reviews)\.html$/.test(pathname);
  if(extraContext&&hero&&!document.querySelector('.solutions-switcher')){
    const isArticles=/\/articles\.html$/.test(pathname);
    const previous=isArticles?{href:'news.html',label:'Новости'}:{href:'clients.html',label:'Наши клиенты'};
    const next=isArticles?{href:'#archive',label:'Архив статей'}:{href:'#letters',label:'Письма клиентов'};
    const hub=isArticles?{href:'articles.html',label:'Все статьи'}:{href:'clients.html',label:'Все клиенты'};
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

  if((document.querySelector('.context-nav')||document.querySelector('.solutions-switcher')||document.querySelector('.product-switcher'))&&!document.getElementById('context-nav-style')){
    const style=document.createElement('style');
    style.id='context-nav-style';
    style.textContent='.context-nav,.solutions-switcher{position:sticky;top:var(--site-header-height,64px);z-index:25;border-block:1px solid var(--line);background:var(--paper);box-shadow:0 10px 24px #2633470b}.context-nav .wrap{display:flex;align-items:center;min-height:58px}.context-nav a{display:inline-flex;align-items:center;gap:14px;color:var(--muted);font-size:10px;font-weight:900;letter-spacing:.13em;line-height:1;text-decoration:none;text-transform:uppercase}.context-nav a svg{display:grid;place-items:center;flex:0 0 42px;width:42px;height:42px;padding:10px;border:1px solid var(--line);border-radius:50%;background:var(--paper);box-shadow:0 7px 16px #26334714;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:1.8;transition:transform .18s,border-color .18s,background .18s,color .18s,box-shadow .18s}.context-nav a:hover,.context-nav a:focus-visible{color:var(--red);outline:none}.context-nav a:hover svg,.context-nav a:focus-visible svg{border-color:var(--red);background:var(--red);color:#fff;box-shadow:0 10px 22px #e30f2d30;transform:translateX(-2px)}.solutions-switcher .wrap{display:flex;align-items:center;min-height:58px}.solutions-switcher-layout{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;width:100%;gap:18px}.solutions-switcher-toolbar{display:flex;align-items:center;gap:14px}.solutions-switcher-neighbor{overflow:hidden;color:var(--muted);font-size:10px;font-weight:900;letter-spacing:.1em;line-height:1.15;text-decoration:none;text-transform:uppercase;white-space:nowrap;text-overflow:ellipsis}.solutions-switcher-neighbor--previous{justify-self:end;text-align:right}.solutions-switcher-neighbor--next{justify-self:start;text-align:left}.solutions-switcher-neighbor:hover,.solutions-switcher-neighbor:focus-visible,.solutions-switcher-label:hover,.solutions-switcher-label:focus-visible{color:var(--red);outline:none}.solutions-switcher-label{min-width:118px;color:var(--muted);font-size:10px;font-weight:900;letter-spacing:.13em;line-height:1;text-align:center;text-decoration:none;text-transform:uppercase}.solutions-switcher-control{display:grid;place-items:center;width:42px;height:42px;padding:0;border:1px solid var(--line);border-radius:50%;background:var(--paper);color:var(--ink);box-shadow:0 7px 16px #26334714;cursor:pointer;transition:transform .18s,border-color .18s,background .18s,color .18s}.solutions-switcher-control svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:1.8}.solutions-switcher-control:hover,.solutions-switcher-control:focus-visible{border-color:var(--red);background:var(--red);color:#fff;box-shadow:0 10px 22px #e30f2d30;outline:none}.solutions-switcher-control:first-child:hover,.solutions-switcher-control:first-child:focus-visible{transform:translateX(-2px)}.solutions-switcher-control:last-child:hover,.solutions-switcher-control:last-child:focus-visible{transform:translateX(2px)}@media(max-width:700px){.solutions-switcher-layout{gap:9px}.solutions-switcher-toolbar{gap:8px}.solutions-switcher-label{min-width:92px;font-size:9px}.solutions-switcher-neighbor{font-size:9px;letter-spacing:.07em}}@media(max-width:480px){.solutions-switcher .wrap{min-height:88px}.solutions-switcher-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:auto auto;gap:10px 12px;padding:10px 0}.solutions-switcher-toolbar{grid-column:1/-1;grid-row:1;justify-self:center}.solutions-switcher-neighbor{display:block;max-width:100%;overflow-wrap:anywhere;white-space:normal;font-size:9px;line-height:1.3}.solutions-switcher-neighbor--previous{grid-column:1;grid-row:2;justify-self:start;text-align:left}.solutions-switcher-neighbor--next{grid-column:2;grid-row:2;justify-self:end;text-align:right}}';
    style.textContent+='html.support-context-page main :is(section[id],article[id],div[id],nav[id],a[id],h2[id],h3[id]):not(.hero *){scroll-margin-top:calc(var(--site-header-height,64px) + var(--support-strip-height,60px) + 18px)}.support-context-switcher .solutions-switcher-neighbor{white-space:normal;overflow-wrap:anywhere;line-height:1.3}.support-context-switcher .solutions-switcher-control:focus-visible,.support-context-switcher a:focus-visible{outline:2px solid var(--red);outline-offset:3px}@media(max-width:480px){html.support-context-page{--support-strip-height:90px}}';
    style.textContent+="\n/* Unified navigation rhythm across every section. Retain all contextual routes. */\nhtml body main :is(nav.solutions-switcher,.product-switcher){top:var(--site-header-height,64px);z-index:25}\nhtml body main nav.solutions-switcher > .wrap{display:flex;align-items:center;width:min(calc(100% - 48px),1180px);max-width:1180px;min-height:58px;margin-inline:auto;padding:0}\nhtml body main nav.solutions-switcher .solutions-switcher-layout{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;width:100%;gap:clamp(20px,4vw,64px);padding:0}\nhtml body main nav.solutions-switcher .solutions-switcher-toolbar{display:flex;justify-content:center;align-items:center;gap:14px;min-width:0}\nhtml body main nav.solutions-switcher :is(.solutions-switcher-neighbor,.solutions-switcher-label),html body main .product-switcher :is(.product-parent-link,.product-next-link,.product-carousel-label){font-family:inherit;font-size:10px;font-weight:900;letter-spacing:.1em;line-height:1.3;text-transform:uppercase;text-decoration:none}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor{display:block;min-width:0;max-width:100%;white-space:normal;overflow-wrap:normal;overflow:visible;text-overflow:clip}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor--previous{justify-self:end;text-align:right}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor--next{justify-self:start;text-align:left}\nhtml body main nav.solutions-switcher .solutions-switcher-label{display:block;min-width:136px;max-width:200px;text-align:center;white-space:normal}\nhtml body main nav.solutions-switcher .solutions-switcher-control,html body main .product-switcher .product-carousel-control{box-sizing:border-box;display:grid;place-items:center;flex:0 0 42px;width:42px;height:42px;min-width:42px;border-radius:50%;padding:0;text-decoration:none}\nhtml body main nav.solutions-switcher .solutions-switcher-control svg{width:20px;height:20px;fill:none;stroke:currentColor}\nhtml body main .product-switcher > .wrap{width:min(calc(100% - 48px),1180px);max-width:1180px;min-height:58px;margin-inline:auto;padding:8px 0}\nhtml body main .product-switcher .product-switcher-row{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:clamp(20px,4vw,64px);align-items:center}\nhtml body main .product-switcher :is(.product-parent-link,.product-next-link){min-width:0;white-space:normal;overflow-wrap:normal}\nhtml body main .product-switcher .product-carousel-toolbar{gap:14px}\nhtml body main :is(nav.solutions-switcher,.product-switcher) :is(a,button):focus-visible{outline:2px solid var(--red);outline-offset:3px}\n@media(max-width:900px){html body main nav.solutions-switcher .solutions-switcher-layout,html body main .product-switcher .product-switcher-row{gap:16px}html body main nav.solutions-switcher .solutions-switcher-toolbar,html body main .product-switcher .product-carousel-toolbar{gap:8px}html body main nav.solutions-switcher .solutions-switcher-label{min-width:104px}}\n@media(max-width:700px){html body main :is(nav.solutions-switcher,.product-switcher) > .wrap{width:min(calc(100% - 32px),1180px);min-height:88px}html body main nav.solutions-switcher .solutions-switcher-layout,html body main .product-switcher .product-switcher-row{grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:auto auto;gap:8px 20px;padding:8px 0}html body main nav.solutions-switcher .solutions-switcher-toolbar,html body main .product-switcher .product-carousel-toolbar{grid-column:1/-1;grid-row:1;justify-self:center}html body main nav.solutions-switcher .solutions-switcher-neighbor--previous,html body main .product-switcher .product-parent-link{grid-column:1;grid-row:2;justify-self:start;text-align:left}html body main nav.solutions-switcher .solutions-switcher-neighbor--next,html body main .product-switcher .product-next-link{grid-column:2;grid-row:2;justify-self:end;text-align:right}html body main nav.solutions-switcher :is(.solutions-switcher-neighbor,.solutions-switcher-label),html body main .product-switcher :is(.product-parent-link,.product-next-link,.product-carousel-label){font-size:9px;letter-spacing:.07em}}\n";
    style.textContent+="\n/* Compact contextual navigation, shared across all sections. */\nhtml body main :is(.context-nav,.solutions-switcher,.product-switcher){box-shadow:none}\nhtml body main :is(.context-nav,.solutions-switcher,.product-switcher) > .wrap{min-height:50px;padding-block:4px}\nhtml body main nav.solutions-switcher :is(.solutions-switcher-neighbor,.solutions-switcher-label),html body main .product-switcher :is(.product-parent-link,.product-next-link,.product-carousel-label),html body main .context-nav a{font-size:13px;font-weight:550;letter-spacing:normal;text-transform:none;line-height:1.35}\nhtml body main nav.solutions-switcher .solutions-switcher-label,html body main .product-switcher .product-carousel-label{color:var(--ink);font-weight:750;position:relative;padding-block:5px}\nhtml body main nav.solutions-switcher .solutions-switcher-label::after,html body main .product-switcher .product-carousel-label::after{content:\"\";position:absolute;bottom:0;left:50%;transform:translateX(-50%);width:32px;height:2px;background:var(--red)}\nhtml body main nav.solutions-switcher .solutions-switcher-control,html body main .product-switcher .product-carousel-control,html body main .context-nav a svg{border:0;border-radius:0;background:transparent;box-shadow:none;color:var(--muted);width:36px;height:36px;min-width:36px;flex-basis:36px}\nhtml body main nav.solutions-switcher .solutions-switcher-control:is(:hover,:focus-visible),html body main .product-switcher .product-carousel-control:is(:hover,:focus-visible),html body main .context-nav a:is(:hover,:focus-visible) svg{background:transparent;box-shadow:none;color:var(--red)}\nhtml body main nav.solutions-switcher .solutions-switcher-layout{grid-template-columns:36px minmax(0,1fr) minmax(136px,1fr) minmax(0,1fr) 36px;grid-template-rows:auto;gap:6px;padding:0}\nhtml body main nav.solutions-switcher .solutions-switcher-toolbar{display:contents}\nhtml body main nav.solutions-switcher .solutions-switcher-control:first-child{grid-column:1;grid-row:1}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor--previous{grid-column:2;grid-row:1;justify-self:start;text-align:left}\nhtml body main nav.solutions-switcher .solutions-switcher-label{grid-column:3;grid-row:1;justify-self:center;min-width:0;max-width:100%}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor--next{grid-column:4;grid-row:1;justify-self:end;text-align:right}\nhtml body main nav.solutions-switcher .solutions-switcher-control:last-child{grid-column:5;grid-row:1}\n@media(max-width:700px){html body main nav.solutions-switcher .solutions-switcher-layout{grid-template-columns:36px minmax(0,1fr) minmax(0,1fr) 36px;grid-template-rows:auto auto;gap:2px 6px;padding-block:4px}html body main nav.solutions-switcher .solutions-switcher-label{grid-column:1/-1;grid-row:1}html body main nav.solutions-switcher .solutions-switcher-control:first-child,html body main nav.solutions-switcher .solutions-switcher-control:last-child,html body main nav.solutions-switcher .solutions-switcher-neighbor--previous,html body main nav.solutions-switcher .solutions-switcher-neighbor--next{grid-row:2}html body main nav.solutions-switcher .solutions-switcher-neighbor--next{grid-column:3}html body main nav.solutions-switcher .solutions-switcher-control:last-child{grid-column:4}html body main nav.solutions-switcher .solutions-switcher-neighbor{font-size:12px;overflow-wrap:anywhere}}\n";
    style.textContent+="\nhtml body main :is(.context-nav,.solutions-switcher,.product-switcher){background:color-mix(in srgb,var(--paper) 35%,var(--canvas) 65%);box-shadow:none}\nhtml body main :is(.context-nav,.solutions-switcher,.product-switcher) > .wrap{min-height:48px;padding-block:3px}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor,html body main .product-switcher :is(.product-parent-link,.product-next-link),html body main .context-nav a{font-size:12px;font-weight:500;color:var(--muted)}\nhtml body main nav.solutions-switcher .solutions-switcher-label,html body main .product-switcher .product-carousel-label{font-size:13px;font-weight:600;color:var(--ink)}\nhtml body main nav.solutions-switcher .solutions-switcher-neighbor:is(:hover,:focus-visible),html body main .product-switcher :is(.product-parent-link,.product-next-link):is(:hover,:focus-visible),html body main .context-nav a:is(:hover,:focus-visible){color:var(--red)}\n";
    style.textContent+="\nhtml body main :is(nav.solutions-switcher,.product-switcher) :is(.solutions-switcher-control,.product-carousel-control):hover,html body main .context-nav a:hover svg{background:transparent!important;border-color:transparent!important;box-shadow:none!important;color:#3278B5!important;transform:none!important}\nhtml body main :is(nav.solutions-switcher,.product-switcher) :is(.solutions-switcher-control,.product-carousel-control):hover svg{color:#3278B5!important;stroke:currentColor}\nhtml body main :is(nav.solutions-switcher,.product-switcher) :is(.solutions-switcher-control,.product-carousel-control):hover:not(:focus-visible){outline:none!important}\n";
    style.textContent+=`
/* Company / Reviews — canonical contextual strip on all public pages. */
html body main :is(nav.solutions-switcher,.context-nav){
  --context-bg:color-mix(in srgb,#fff 35%,#f5f8fc 65%);
  --context-line:#dce6ee;--context-ink:#193048;--context-muted:#61768b;
  background:var(--context-bg);border-color:var(--context-line);
  font-family:Inter,Arial,sans-serif;
}
html[data-theme=dark] body main :is(nav.solutions-switcher,.context-nav){
  --context-bg:color-mix(in srgb,#1b2c42 35%,#111c2c 65%);
  --context-line:#374e64;--context-ink:#edf5fd;--context-muted:#b9cadd;
}
html body main nav.solutions-switcher .solutions-switcher-label{
  color:var(--context-ink);font-family:Inter,Arial,sans-serif;font-size:13px;font-weight:600;line-height:1.35;
}
html body main nav.solutions-switcher .solutions-switcher-neighbor,
html body main .context-nav a{
  color:var(--context-muted);font-family:Inter,Arial,sans-serif;font-size:12px;font-weight:500;line-height:1.35!important;
}
html body main nav.solutions-switcher .solutions-switcher-label::after{background:#e30f2d!important}
html body main nav.solutions-switcher .solutions-switcher-control,
html body main .context-nav a svg{
  border:0!important;border-radius:0!important;background:transparent!important;
  color:var(--context-muted)!important;box-shadow:none!important;transition:none!important;
}
html body main nav.solutions-switcher .solutions-switcher-control:is(:hover,:focus-visible),
html body main .context-nav a:is(:hover,:focus-visible) svg{
  color:#3278B5!important;transform:none!important;background:transparent!important;box-shadow:none!important;
}
html body main :is(nav.solutions-switcher,.context-nav) :is(a,button):focus-visible{
  outline:2px solid #e30f2d;outline-offset:3px;
}
html body main nav.solutions-switcher .solutions-switcher-neighbor:is(:hover,:focus-visible),
html body main nav.solutions-switcher .solutions-switcher-label:is(:hover,:focus-visible),
html body main .context-nav a:is(:hover,:focus-visible){color:#b82743}
html[data-theme=dark] body main :is(nav.solutions-switcher,.context-nav) a:is(:hover,:focus-visible){color:#ff9bb0}
/* News had its own tablet grid: use the same breakpoint and columns as Company. */
@media (min-width:701px) and (max-width:900px){
  html body main nav.solutions-switcher.news-publication-switcher .solutions-switcher-layout{
    grid-template-columns:36px minmax(0,1fr) minmax(136px,1fr) minmax(0,1fr) 36px;
    grid-template-rows:auto;gap:6px;padding:0;
  }
  html body main nav.solutions-switcher.news-publication-switcher .solutions-switcher-neighbor--previous{grid-column:2;grid-row:1}
  html body main nav.solutions-switcher.news-publication-switcher .solutions-switcher-neighbor--next{grid-column:4;grid-row:1}
}
@media (min-width:481px) and (max-width:700px){
  html body main nav.solutions-switcher.news-publication-switcher .solutions-switcher-layout{
    grid-template-columns:36px minmax(0,1fr) minmax(0,1fr) 36px;
    grid-template-rows:auto auto;gap:2px 6px;padding:4px 0;
  }
  html body main nav.solutions-switcher.news-publication-switcher .solutions-switcher-neighbor--previous{grid-column:2;grid-row:2}
  html body main nav.solutions-switcher.news-publication-switcher .solutions-switcher-neighbor--next{grid-column:3;grid-row:2}
}
html body main .product-sector-links{
  display:flex;justify-content:center;flex-wrap:wrap;gap:12px 24px;padding-block:14px;
}
html body main .product-sector-links a{color:var(--ink);text-decoration:underline;text-underline-offset:3px}
`;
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
      <div class="footer-details"><b>ООО «МДИС»</b><address>123022, Россия, г. Москва, ул. 1905 года, д. 7, стр. 1</address><a class="footer-directions-link" href="contacts.html">Контакты и&nbsp;схема проезда</a><a class="footer-general-phone" href="tel:+74957833379">+7 (495) 783-33-79</a></div>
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
