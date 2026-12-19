(()=>{
  const header=document.querySelector('.header');
  // Remove the retired review banner from all pages using the shared header.
  for (const banner of document.querySelectorAll('.demo, .demo-bar')) {
    if (banner.textContent.replace(/\s+/g,' ').trim()==='Версия для согласования') banner.remove();
  }
  if(!header)return;

  // The user-selected theme must survive navigation and a full page reload.
  // Inline page bootstraps may set the theme earlier; this shared fallback
  // handles pages without one and keeps the theme toggle in sync.
  try {
    const savedTheme=localStorage.getItem('mdis-theme');
    if(savedTheme==='light'||savedTheme==='dark'){
      document.documentElement.dataset.theme=savedTheme;
    }else if(window.matchMedia){
      document.documentElement.dataset.theme=window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
    }
  }catch(error){}

  const pathname=decodeURIComponent(location.pathname);
  const source=pathname.includes('/макеты/');
  const localPreview=location.protocol==='file:'&&pathname.includes('/предпросмотр_руководство/');
  const page=(sourceName,previewName,liveName)=>source?sourceName:(localPreview?previewName:liveName);
  const paths={
    home:page('../публикация/предпросмотр_руководство/phantom-home.html','phantom-home.html','phantom-home.html'),
    crm:page('02_Готовый_вариант_Интеграция_Фантом_и_1С_CRM.html','index.html','index.html'),
    atom:page('atom-energy.html','atom-energy.html','atom-energy.html'),
    commercial:page('commercial.html','commercial.html','commercial.html'),
    industrial:page('industrial.html','industrial.html','industrial.html'),
    government:page('government.html','government.html','government.html'),
    financial:page('financial.html','financial.html','financial.html'),
    autoDealers:page('auto-dealers.html','auto-dealers.html','auto-dealers.html'),
    catalog:page('phantom-catalog.html','phantom-catalog.html','phantom-catalog.html'),
    telephone:page('telephone-recording.html','telephone-recording.html','telephone-recording.html'),
    dispatcher:page('dispatcher-recording.html','dispatcher-recording.html','dispatcher-recording.html'),
    pultex:page('pultex.html','pultex.html','pultex.html'),
    cross:page('phantom-cross.html','phantom-cross.html','phantom-cross.html'),
    schemes:page('connection-schemes.html','connection-schemes.html','connection-schemes.html'),
    personal:page('personal-solutions.html','personal-solutions.html','personal-solutions.html'),
    modernization:page('modernization.html','modernization.html','modernization.html'),
    training:page('training.html','training.html','training.html'),
    support:page('support.html','support.html','support.html'),
    company:page('company.html','company.html','company.html'),
    contacts:page('contacts.html','contacts.html','contacts.html'),
    clients:page('clients.html','clients.html','clients.html'),
    partners:page('partners.html','partners.html','partners.html'),
    history:page('history.html','history.html','history.html'),
    news:page('news.html','news.html','news.html'),
    articles:page('articles.html','articles.html','articles.html'),
    certificates:page('certificates.html','certificates.html','certificates.html'),
    requisites:page('requisites.html','requisites.html','requisites.html'),
    rewards:page('rewards.html','rewards.html','rewards.html'),
    privacy:page('privacy-policy.html','privacy-policy.html','privacy-policy.html'),
    cookie:page('cookie-policy.html','cookie-policy.html','cookie-policy.html'),
    ipTelephony:page('ip-telephony.html','ip-telephony.html','ip-telephony.html'),
    electro:page('03_Готовый_вариант_Электроэнергетика.html','electroenergetika.html','electroenergetika.html'),
    aviation:page('10_Готовый_вариант_Авиация_и_транспорт.html','aviation-transport.html','aviation-transport.html'),
    selective:page('05_Готовый_вариант_Селективная_запись.html','selective-recording.html','selective-recording.html'),
    pro5:page('06_Phantom_Pro_уровень_5.html','phantom-pro-level-5.html','phantom-pro-level-5.html'),
    pro6:page('07_Phantom_Pro_уровень_6.html','phantom-pro-level-6.html','phantom-pro-level-6.html'),
    pc2:page('08_Phantom_PC_2.html','phantom-pc-2.html','phantom-pc-2.html'),
    ultra:page('09_Фантом_Ультра.html','phantom-ultra.html','phantom-ultra.html'),
    aviaton:page('11_Готовый_вариант_Авиатон.html','aviaton.html','aviaton.html')
  };
  const solutionGroups=[
    {title:'По\u00a0отраслям',items:[
      {label:'Атомная энергетика',href:paths.atom},
      {label:'Электроэнергетика',href:paths.electro},
      {label:'Промышленные предприятия',href:paths.industrial},
      {label:'Коммерческие предприятия',href:paths.commercial},
      {label:'Авиация и\u00a0транспорт',href:paths.aviation},
      {label:'Госструктуры',href:paths.government},
      {label:'Финансовые организации',href:paths.financial},
      {label:'Автосалоны',href:paths.autoDealers}
    ]},
    {title:'По\u00a0задачам',items:[
      {label:'Запись телефонных переговоров',href:paths.telephone},
      {label:'Запись диспетчерских переговоров',href:paths.dispatcher},
      {label:'Запись IP\u2011телефонии',href:paths.ipTelephony},
      {label:'Селективная запись',href:paths.selective},
      {label:'Интеграция с\u00a01С:CRM',href:paths.crm},
      {label:'Индивидуальная разработка',href:paths.personal}
    ]}
  ];
  const productGroups=[
    {title:'Оборудование',items:[
      {label:'Phantom Pro уровня 6',href:paths.pro6},
      {label:'Phantom Pro уровня 5',href:paths.pro5},
      {label:'Phantom PC 2',href:paths.pc2},
      {label:'Phantom MICRO',href:'phantom-micro.html'},
      {label:'Phantom Ultra',href:paths.ultra},
      {label:'Интерфейсные платы',href:'phantom-boards.html'}
    ]},
    {title:'Программное обеспечение',items:[
      {label:'Phantom Cross',href:paths.cross},
      {label:'Phantom Active',href:'phantom-active.html'},
      {label:'Мониторинг Phantom',href:'phantom-monitoring.html'},
      {label:'ASR – переговоры в тексте',href:'phantom-asr.html'},
      {label:'Granulex',href:'https://granulex.ru/'}
    ]},
    {title:'Специализированные комплексы',items:[
      {label:'Станция записи',href:'stantsiya-zapisi.html'},
      {label:'Авиатон',href:paths.aviaton},
      {label:'PultEx',href:paths.pultex}
    ]}
  ];
  const solutions=solutionGroups.flatMap(g=>g.items);
  const products=productGroups.flatMap(g=>g.items);
  const cards=list=>list.map(item=>`<a class="site-menu-card" href="${item.href}">${item.label}<b aria-hidden="true">↗</b></a>`).join('');
  const groupedCards=groups=>groups.map(g=>`<div class="site-menu-group"><div class="site-menu-group-title">${g.title}</div><div class="site-menu-group-links">${g.items.map(item=>`<a class="site-menu-card" href="${item.href}">${item.label}</a>`).join('')}</div></div>`).join('');
  const desktopMenu=(label,list,allHref,allLabel,edge=false,groups=null,single=false)=>{
    return `<details class="site-menu${edge?' site-menu--edge':''}"><summary>${label}<i aria-hidden="true"></i></summary><section class="site-menu-panel${label==='Компания'?' site-menu-panel--company':''}${groups?' site-menu-panel--grouped site-menu-panel--'+groups.length:''}${single?' site-menu-panel--single':''}"><div class="site-menu-list${groups?' site-menu-list--grouped':''}">${groups?groupedCards(groups):cards(list)}</div>${allHref?`<a class="site-menu-all" href="${allHref}">${allLabel}<b aria-hidden="true">→</b></a>`:''}</section></details>`;
  };
  const mobileMenu=(label,list,allHref,allLabel,groups=null)=>{
    return `<details class="site-mobile-group"><summary>${label}<i aria-hidden="true"></i></summary><div${groups?' class="site-mobile-grouped"':''}>${groups?groupedCards(groups):cards(list)}${allHref?`<a class="site-mobile-all" href="${allHref}">${allLabel}</a>`:''}</div></details>`;
  };
  const companyItems=[
    {label:'О компании',href:paths.company},
    {label:'История МДИС',href:paths.history},
    {label:'Сертификаты и лицензии',href:paths.certificates},
    {label:'Реквизиты',href:paths.requisites},
    {label:'Наши клиенты',href:paths.clients},
    {label:'Отзывы клиентов',href:'reviews.html'},
    {label:'Партнёры',href:paths.partners},
    {label:'Награды',href:paths.rewards}
  ];
  // Internal progress control: preview hosts only, never public mdis.ru.
  const showDevProgress=location.protocol==='file:'||['localhost','127.0.0.1','relay.mixerland.ru','review.212-113-106-157.sslip.io'].includes(location.hostname.toLowerCase());
  const devProgressHref=page('../публикация/предпросмотр_руководство/migration-progress.html','migration-progress.html','migration-progress.html');
  const devProgressButton=showDevProgress?'<a class="site-dev-progress" href="'+devProgressHref+'" aria-label="Прогресс переноса сайта"><span class="site-dev-tag">DEV</span><span class="site-dev-label">Прогресс переноса</span></a>':'';
  const devProgressMobile=showDevProgress?'<a class="site-dev-mobile-link" href="'+devProgressHref+'">● DEV · Прогресс переноса сайта</a>':'';
  const isContactsPage=/\/contacts\.html$/.test(pathname);
  const isNewsPage=/\/news\.html$/.test(pathname);
  const isNewsArticle=/\/news-[^/]+\.html$/.test(pathname);
  const isArticlesPage=/\/articles\.html$/.test(pathname);
  // Publications combine editorial pages; Contacts remain direct.
  const publicationItems=[{label:'Новости',href:paths.news},{label:'Статьи',href:paths.articles}];
  const contactLink=`<a href="${paths.contacts}"${isContactsPage?' aria-current="page"':''}>Контакты</a>`;
  const isSupportHub=/\/support\.html$/.test(pathname);
  const isDocumentationChild=/\/(?:support-phantom-(?:cross|active|4|2|ultra)|support-stantsiya-zapisi|connection-schemes)\.html$/.test(pathname);
  const isSupportChild=/\/(?:support-consent|faq|modernization|training)\.html$/.test(pathname);
  const documentationItems=[
    {label:'Phantom Cross',href:'support-phantom-cross.html'},
    {label:'Phantom Active',href:'support-phantom-active.html'},
    {label:'Phantom 4',href:'support-phantom-4.html'},
    {label:'Phantom 2',href:'support-phantom-2.html'},
    {label:'Phantom Ultra',href:'support-phantom-ultra.html'},
    {label:'Станция записи',href:'support-stantsiya-zapisi.html'},
    {label:'Схемы подключения',href:paths.schemes}
  ];
  const supportItems=[
    {label:'Вопросы и ответы',href:'faq.html'},
    {label:'Техническая поддержка',href:paths.support},
    {label:'Комплексная модернизация',href:paths.modernization},
    {label:'Обучение',href:paths.training}
  ];
  const desktopNav=`${desktopMenu('Решения',solutions,null,null,false,solutionGroups)}${desktopMenu('Продукты',products,paths.catalog,'Каталог продуктов',false,productGroups)}${desktopMenu('Документация',documentationItems,null,null,true)}${desktopMenu('Поддержка',supportItems,null,null,true,null,true)}${desktopMenu('Компания',companyItems,null,null,true)}${desktopMenu('Публикации',publicationItems,null,null,true,null,true)}${contactLink}`;
  const mobileNav=`${mobileMenu('Решения',solutions,null,null,solutionGroups)}${mobileMenu('Продукты',products,paths.catalog,'Каталог продуктов',productGroups)}${mobileMenu('Документация',documentationItems,null,null)}${mobileMenu('Поддержка',supportItems,null,null)}${mobileMenu('Компания',companyItems,null,null)}${mobileMenu('Публикации',publicationItems,null,null)}${contactLink}`;

  header.className='header site-header';
  const brandLogoPath=document.documentElement.dataset.theme==='dark'?'assets/logos/phantom.svg':'assets/logos/phantom-black.svg';
  header.innerHTML=`<div class="wrap header-in site-header-in"><a class="brand site-brand" href="${paths.home}" aria-label="Phantom — главная"><img class="site-brand-logo" src="${brandLogoPath}" alt="Phantom"></a><nav class="nav site-nav" aria-label="Основная навигация">${desktopNav}</nav>${devProgressButton}<button class="site-theme-toggle" id="theme-toggle" type="button" aria-label="Переключить цветовую тему"></button><details class="mobile-menu site-mobile-menu"><summary aria-label="Открыть меню"></summary><nav class="site-mobile-popover" aria-label="Основная навигация">${mobileNav}${devProgressMobile}</nav></details></div>`;

  const currentPath=decodeURIComponent(location.pathname).replace(/\/+$/,'');
  const isCurrent=item=>{try{const url=new URL(item.href,location.href);return url.origin===location.origin&&decodeURIComponent(url.pathname).replace(/\/+$/,'')===currentPath}catch(error){return false}};
  const isCompanyLegalPage=/\/(?:privacy-policy|cookie-policy|company|clients|requisites|partners|rewards|history|reviews|certificates)\.html$/.test(currentPath);
  const syncCurrentGroup=()=>{
    const currentGroup=isCompanyLegalPage?4:(isNewsPage||isNewsArticle||isArticlesPage)?5:isDocumentationChild?2:(isSupportHub||isSupportChild)?3:solutions.some(isCurrent)?0:(products.some(isCurrent)||/\/(?:phantom-catalog|0[6-9]_[^/]+)\.html$/.test(currentPath))?1:-1;
    const desktopGroups=header.querySelectorAll('.site-menu');
    const mobileGroups=header.querySelectorAll('.site-mobile-group');
    desktopGroups.forEach((g,i)=>{g.classList.toggle('site-menu--current',i===currentGroup);const summary=g.querySelector('summary');if(i===currentGroup)summary.setAttribute('aria-current','page');else summary.removeAttribute('aria-current')});
    mobileGroups.forEach((g,i)=>{g.classList.toggle('site-mobile-group--current',i===currentGroup);const summary=g.querySelector('summary');if(i===currentGroup)summary.setAttribute('aria-current','page');else summary.removeAttribute('aria-current')});
    for(const g of [desktopGroups[5],mobileGroups[5]]){
      if(!g)continue;
      for(const a of g.querySelectorAll('a.site-menu-card')){
        if((isNewsPage||isArticlesPage)&&isCurrent({href:a.getAttribute('href')}))a.setAttribute('aria-current','page');
        else a.removeAttribute('aria-current');
      }
    }
  };
  syncCurrentGroup();
  if(isSupportHub)window.addEventListener('hashchange',syncCurrentGroup);

  const mobile=header.querySelector('.site-mobile-menu');
  const themeToggle=header.querySelector('.site-theme-toggle');
  const renderTheme=()=>{
    const dark=document.documentElement.dataset.theme==='dark';
    const logo=header.querySelector('.site-brand-logo');
    if(logo)logo.setAttribute('src',dark?'assets/logos/phantom.svg':'assets/logos/phantom-black.svg');
    themeToggle.innerHTML=dark
      ?'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
      :'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
    themeToggle.setAttribute('aria-label',dark?'Переключить на светлую тему':'Переключить на тёмную тему');
    themeToggle.title=dark?'Светлая тема':'Тёмная тема';
    themeToggle.setAttribute('aria-pressed',String(dark));
  };
  themeToggle.addEventListener('click',()=>{
    document.documentElement.dataset.theme=document.documentElement.dataset.theme==='dark'?'light':'dark';
    try{localStorage.setItem('mdis-theme',document.documentElement.dataset.theme)}catch(error){}
    renderTheme();
  });
  renderTheme();
  const openSiteGroup=label=>{
    const narrow=window.matchMedia('(max-width:1080px)').matches;
    const groups=[...header.querySelectorAll(narrow?'.site-mobile-group':'.site-menu')];
    const group=groups.find(g=>g.querySelector('summary')?.textContent.trim()===label);
    if(!group)return false;
    groups.forEach(g=>{if(g!==group)g.removeAttribute('open')});
    if(narrow)mobile?.setAttribute('open','');
    group.setAttribute('open','');
    group.querySelector('summary')?.focus({preventScroll:true});
    return true;
  };
  if(location.hash==='#documentation-menu')openSiteGroup('Документация');
  document.addEventListener('click',event=>{
    const opener=event.target.closest?.('[data-open-site-menu]');
    if(opener&&!event.defaultPrevented&&event.button===0&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey&&openSiteGroup(opener.dataset.openSiteMenu)){event.preventDefault();return;}
    if(mobile&&!mobile.contains(event.target))mobile.removeAttribute('open');
    header.querySelectorAll('.site-menu[open]').forEach(menu=>{if(!menu.contains(event.target))menu.removeAttribute('open')});
  });
  header.addEventListener('keydown',event=>{
    if(event.key!=='Escape')return;
    const openMenu=header.querySelector('.site-menu[open],.site-mobile-group[open]');
    if(openMenu){
      openMenu.removeAttribute('open');
      openMenu.querySelector('summary')?.focus();
      event.stopPropagation();
    }else if(mobile?.hasAttribute('open')){
      mobile.removeAttribute('open');
      mobile.querySelector('summary')?.focus();
    }
  });

  if(document.getElementById('site-header-style'))return;
  const style=document.createElement('style');
  style.id='site-header-style';
  style.textContent=`
    :root{--site-header-height:64px}
    .site-header{position:sticky;top:0;z-index:30;border-bottom:1px solid color-mix(in srgb,var(--line) 82%,transparent);background:color-mix(in srgb,var(--paper) 80%,transparent);backdrop-filter:blur(16px) saturate(1.12)}
    .site-header .site-header-in{display:flex;align-items:center;min-height:var(--site-header-height);gap:clamp(12px,1.35vw,20px)}
    .site-header .site-brand{display:flex;flex:0 0 auto;align-items:center;margin-right:auto;text-decoration:none}
    .site-header .site-brand-logo{display:block;width:108px;height:auto}
    .site-header .site-nav{display:flex;align-items:stretch;gap:clamp(16px,1.45vw,22px);margin-left:0;color:var(--muted);font-size:13px;font-weight:600}
    .site-header .site-nav>a,.site-header .site-menu>summary{position:relative;display:flex;align-items:center;gap:5px;height:var(--site-header-height);padding:0;color:inherit;font:inherit;text-decoration:none;white-space:nowrap;cursor:pointer;list-style:none}
    .site-header .site-menu>summary::-webkit-details-marker{display:none}
    .site-header .site-menu>summary i{width:6px;height:6px;border-right:1.4px solid currentColor;border-bottom:1.4px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .18s}
    .site-header .site-menu[open]>summary i{transform:translateY(2px) rotate(225deg)}
    .site-header .site-nav>a:nth-child(1),.site-header .site-nav>.site-menu:nth-child(1)>summary{color:color-mix(in srgb,var(--ink) 42%,var(--muted))}
    .site-header .site-nav>a:nth-child(2),.site-header .site-nav>.site-menu:nth-child(2)>summary{color:color-mix(in srgb,var(--ink) 36%,var(--muted))}
    .site-header .site-nav>a:nth-child(3),.site-header .site-nav>.site-menu:nth-child(3)>summary{color:color-mix(in srgb,var(--ink) 30%,var(--muted))}
    .site-header .site-nav>a:nth-child(4),.site-header .site-nav>.site-menu:nth-child(4)>summary{color:color-mix(in srgb,var(--ink) 24%,var(--muted))}
    .site-header .site-nav>a:nth-child(5),.site-header .site-nav>.site-menu:nth-child(5)>summary{color:color-mix(in srgb,var(--ink) 18%,var(--muted))}
    .site-header .site-nav>a:nth-child(6),.site-header .site-nav>.site-menu:nth-child(6)>summary{color:color-mix(in srgb,var(--ink) 12%,var(--muted))}
    .site-header .site-nav>a:nth-child(7),.site-header .site-nav>.site-menu:nth-child(7)>summary{color:color-mix(in srgb,var(--ink) 6%,var(--muted))}
    .site-header .site-nav>a:nth-child(8),.site-header .site-nav>.site-menu:nth-child(8)>summary{color:color-mix(in srgb,var(--ink) 0%,var(--muted))}
    .site-header .site-nav>a:after,.site-header .site-menu>summary:after{position:absolute;right:0;bottom:0;left:0;height:2px;background:var(--red);content:"";opacity:0;transform:scaleX(.4);transition:opacity .18s,transform .18s}
    .site-header .site-nav>a[aria-current="page"],.site-header .site-nav>a[data-section-current="true"],.site-header .site-nav>a:hover,.site-header .site-nav>a:focus-visible,.site-header .site-menu>summary:hover,.site-header .site-menu>summary:focus-visible,.site-header .site-menu[open]>summary,.site-header .site-menu--current>summary{color:var(--ink);outline:none}
    .site-header .site-nav>a[aria-current="page"]:after,.site-header .site-nav>a[data-section-current="true"]:after,.site-header .site-nav>a:hover:after,.site-header .site-nav>a:focus-visible:after,.site-header .site-menu>summary:hover:after,.site-header .site-menu>summary:focus-visible:after,.site-header .site-menu[open]>summary:after,.site-header .site-menu--current>summary:after{opacity:1;transform:scaleX(1)}
    /* On pointer hover the underline follows the hovered top-level item;
       when the pointer leaves, the current section keeps its underline.
       Do not hide focus indicators or alter touch/mobile navigation. */
    @media(hover:hover) and (pointer:fine){
      .site-header .site-nav:has(> .site-menu:not(.site-menu--current):hover, > a:not([aria-current="page"]):not([data-section-current="true"]):hover) .site-menu--current>summary:not(:focus-visible):after,
      .site-header .site-nav:has(> .site-menu:hover, > a:not([aria-current="page"]):not([data-section-current="true"]):hover) >a:is([aria-current="page"],[data-section-current="true"]):not(:focus-visible):after{opacity:0;transform:scaleX(.4)}
    }
    .site-header .site-menu{position:relative}
    .site-header .site-menu--edge .site-menu-panel{left:auto;right:-16px}
    .site-header .site-menu-panel{position:absolute;top:calc(var(--site-header-height) - 4px);left:-16px;width:396px;padding:12px 14px 15px;border:1px solid var(--line);border-radius:12px;background:var(--paper);box-shadow:0 18px 42px #12203620}
    .site-header .site-menu-list{display:grid;grid-template-columns:1fr 1fr;gap:4px}
    .site-header .site-menu-panel--company .site-menu-list{grid-auto-flow:column;grid-template-rows:repeat(4,auto)}
    .site-header .site-menu-panel--grouped{width:min(540px,calc(100vw - 32px));max-height:calc(100dvh - var(--site-header-height) - 12px);overflow-y:auto;overscroll-behavior:contain}
    .site-header .site-menu-panel--3{width:min(640px,calc(100vw - 32px))}
    .site-header .site-menu-list--grouped{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
    .site-header .site-menu-panel--3 .site-menu-list--grouped{grid-template-columns:repeat(3,minmax(0,1fr))}
    .site-header .site-menu-group{min-width:0}
    .site-header .site-menu-group-title{padding:7px 8px;color:var(--muted);font-size:12px;font-weight:650;line-height:1.35}
    .site-header .site-menu-group-links{display:grid;gap:2px}
    .site-header .site-menu-group-links .site-menu-card{min-height:32px;padding:7px 8px;font-weight:500;overflow-wrap:anywhere}
    .site-header .site-menu-panel--single{width:min(312px,calc(100vw - 32px))}
    .site-header .site-menu-panel--single .site-menu-list{grid-template-columns:1fr}
    .site-header .site-menu-panel--single .site-menu-card{min-height:39px}
    .site-header .site-menu-panel--single .site-menu-all{padding:12px 8px 3px;font-size:13px}
    @media(min-width:1081px){.site-header .site-nav>.site-menu:nth-child(2) .site-menu-panel--grouped{left:50%;transform:translateX(-42%)}}
    .site-header .site-menu-card{position:relative;display:flex;align-items:center;min-height:46px;padding:9px 27px 9px 10px;border:1px solid transparent;border-radius:8px;color:var(--ink);font-size:12.5px;font-weight:600;line-height:1.25;text-decoration:none;transition:border-color .18s,background .18s,color .18s}
    .site-header .site-menu-card b{position:absolute;right:10px;color:var(--red);font-size:13px}
    .site-header .site-menu-card:hover,.site-header .site-menu-card:focus-visible{border-color:var(--line);background:var(--soft);color:var(--red);outline:none}
    .site-header .site-menu-all{display:flex;align-items:center;justify-content:space-between;margin-top:9px;padding:10px 3px 0;border-top:1px solid var(--line);color:var(--ink);font-size:11.5px;font-weight:700;text-decoration:none}
    .site-header .site-menu-all b{color:var(--red);font-size:15px}.site-header .site-menu-all:hover,.site-header .site-menu-all:focus-visible{color:var(--red);outline:none}
    .site-header .site-menu-footer{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:9px;padding-top:9px;border-top:1px solid var(--line)}
    .site-header .site-menu-footer .site-menu-all{margin:0;padding:9px 10px;border:0;border-radius:7px;background:var(--soft);font-size:12px}
    .site-header .site-menu-footer .site-menu-all:hover,.site-header .site-menu-footer .site-menu-all:focus-visible{background:color-mix(in srgb,var(--red) 7%,var(--soft));outline:2px solid var(--red);outline-offset:1px}
                .site-header .site-theme-toggle{flex:0 0 auto;display:grid;place-items:center;width:36px;height:36px;padding:0;border:1px solid var(--line);border-radius:50%;background:transparent;color:var(--ink);cursor:pointer;transition:background .18s,border-color .18s,color .18s}
    .site-header .site-theme-toggle svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
    .site-header .site-theme-toggle:hover,.site-header .site-theme-toggle:focus-visible{border-color:var(--ink);background:var(--soft);outline:none}
    .site-header .site-dev-progress{display:inline-flex;flex:0 0 auto;align-items:center;justify-content:center;gap:7px;min-height:34px;padding:5px 10px;border:1px solid #cc1637;border-radius:9px;background:linear-gradient(120deg,#f12247,#bf1232);color:#fff;font-size:11.5px;font-weight:790;line-height:1.15;text-decoration:none;white-space:nowrap;box-shadow:0 4px 11px #db154029;transition:transform .18s,box-shadow .18s}
    .site-header .site-dev-progress:hover,.site-header .site-dev-progress:focus-visible{color:#fff;transform:translateY(-1px);box-shadow:0 8px 20px #db154047;outline:2px solid #fb718b;outline-offset:2px}
    .site-header .site-dev-tag{padding:3px 5px;border:1px solid #ffffff88;border-radius:4px;font-size:9px;font-weight:900;letter-spacing:.07em}
    .site-header .site-dev-mobile-link{display:block;padding:12px;border-radius:8px;background:#db1839;color:#fff!important;font-size:13px;font-weight:800;text-decoration:none}
    .site-header .site-mobile-menu{display:none!important}
    @media(min-width:1081px) and (max-width:1360px){.site-header .site-dev-label{max-width:65px;white-space:normal;line-height:1.05}.site-header .site-nav{gap:10px}}
    @media(max-width:1080px){.site-header .site-dev-label{font-size:11px}.site-header .site-dev-progress{margin-left:auto}}
    @media(max-width:560px){.site-header .site-dev-progress{padding:5px 7px;gap:5px}.site-header .site-dev-tag{font-size:8px}.site-header .site-dev-label{max-width:65px;white-space:normal;font-size:10px;line-height:1.1}}
    @media(max-width:1080px){
      :root{--site-header-height:60px}
      .site-header .site-brand-logo{width:104px}
      .site-header .site-nav{display:none!important}.site-header .site-mobile-menu{position:relative;display:block!important}.site-header .site-mobile-menu>summary{display:grid;place-items:center;width:36px;height:36px;list-style:none;border:1px solid var(--line);border-radius:50%;color:var(--ink);cursor:pointer}.site-header .site-mobile-menu>summary::-webkit-details-marker{display:none}.site-header .site-mobile-menu>summary:after{content:none!important}.site-header .site-mobile-menu>summary:before{content:"☰";font-size:18px;line-height:1}.site-header .site-mobile-menu[open]>summary:before{content:"×";font-size:23px;font-weight:400}
      .site-header .site-mobile-popover{position:absolute;top:44px;right:0;display:grid;min-width:min(336px,calc(100vw - 32px));max-height:calc(100vh - var(--site-header-height) - 12px);max-height:calc(100dvh - var(--site-header-height) - 12px);overflow-y:auto;overscroll-behavior:contain;padding:6px;border:1px solid var(--line);border-radius:10px;background:var(--paper);box-shadow:0 18px 42px #12203624}.site-header .site-mobile-popover>a{display:block;padding:10px 11px;border-radius:6px;color:var(--ink);font-size:13px;font-weight:600;text-decoration:none}.site-header .site-mobile-popover>a:hover,.site-header .site-mobile-popover>a:focus-visible{background:var(--soft);color:var(--red);outline:none}
      .site-header .site-mobile-group{border-bottom:1px solid var(--line)}.site-header .site-mobile-group:last-of-type{border-bottom:0}.site-header .site-mobile-group summary{display:flex;align-items:center;justify-content:space-between;padding:10px 11px;color:var(--ink);font-size:13px;font-weight:650;cursor:pointer;list-style:none}.site-header .site-mobile-group--current>summary{color:var(--red)}.site-header .site-mobile-group summary::-webkit-details-marker{display:none}.site-header .site-mobile-group summary:before,.site-header .site-mobile-group summary:after{content:none!important}.site-header .site-mobile-group summary i{width:6px;height:6px;border-right:1.4px solid currentColor;border-bottom:1.4px solid currentColor;transform:translateY(-2px) rotate(45deg)}.site-header .site-mobile-group[open] summary i{transform:translateY(2px) rotate(225deg)}
      .site-header .site-mobile-group>div{display:grid;gap:3px;padding:0 5px 8px}.site-header .site-mobile-group .site-menu-card{min-height:0;padding:8px 26px 8px 8px;font-size:12.5px}.site-header .site-mobile-group .site-menu-card b{right:8px}.site-header .site-mobile-all{padding:8px;color:var(--red);font-size:11.5px;font-weight:700;text-decoration:none}
      .site-header .site-mobile-grouped .site-menu-group+.site-menu-group{border-top:1px solid var(--line);margin-top:5px;padding-top:5px}
      .site-header .site-mobile-grouped .site-menu-group-title{padding:7px 8px 3px}
      .site-header .site-mobile-grouped .site-menu-group-links .site-menu-card{padding:8px;min-height:36px}
      .site-header .site-mobile-grouped .site-mobile-all{border-top:1px solid var(--line);margin-top:5px;padding:11px 8px;font-size:12.5px}
      .site-header .site-mobile-footer{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-top:6px;padding-top:8px;border-top:1px solid var(--line)}
      .site-header .site-mobile-footer .site-mobile-all{display:block;padding:10px 8px;border-radius:6px;background:var(--soft);color:var(--ink);text-align:center}
      .site-header .site-mobile-footer .site-mobile-all:hover,.site-header .site-mobile-footer .site-mobile-all:focus-visible{color:var(--red);outline:2px solid var(--red);outline-offset:1px}
    }
    @media(max-width:560px){:root{--site-header-height:58px}.site-header .site-header-in{gap:8px}.site-header .site-brand-logo{width:98px}.site-header .site-theme-toggle,.site-header .site-mobile-menu>summary{width:34px;height:34px}.site-header .site-theme-toggle svg{width:16px;height:16px}.site-header .site-mobile-popover{top:42px;right:-4px}}
    @media(max-width:360px){.site-header .site-header-in{gap:6px}.site-header .site-dev-progress{padding-inline:5px;gap:4px}}
  `;
  style.textContent+="\n.site-header .site-nav{font-size:14px;font-weight:600}.site-header .site-nav>a:nth-child(n),.site-header .site-nav>.site-menu:nth-child(n)>summary{color:var(--ink)}@media(min-width:1081px) and (max-width:1360px){.site-header .site-nav{font-size:13px}}\n";
  document.head.appendChild(style);
})();
