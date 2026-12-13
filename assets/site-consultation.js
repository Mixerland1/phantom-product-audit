/* Common engineer consultation — same copy/fields/action as phantom-home.html. */
(() => {
  'use strict';
  // Match the visible preceding section, not the hidden legacy request block.
  // Transparent sections inherit the actual painted background of their ancestors.
  const installTransition = section => {
    const main = section.parentElement;
    const rgba = value => {
      const match = value.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+))?\s*\)$/);
      return match ? [+match[1], +match[2], +match[3], match[4] === undefined ? 1 : +match[4]] : null;
    };
    const composite = (a,b) => a.slice(0,3).map((v,i)=>v*a[3]+b[i]*(1-a[3]));
    const painted = element => {
      const layers=[];
      for(let el=element;el;el=el.parentElement){
        const style=getComputedStyle(el);
        // A gradient/photo is already a distinct treatment; don't recolor it.
        if(style.backgroundImage!=='none')return null;
        const color=rgba(style.backgroundColor);
        if(color&&color[3]>0)layers.push(color);
        if(color&&color[3]>=.999)break;
      }
      return layers.reverse().reduce((base,layer)=>composite(layer,base),[255,255,255]);
    };
    const previous = () => {
      for(let el=section.previousElementSibling;el;el=el.previousElementSibling){
        const style=getComputedStyle(el),box=el.getBoundingClientRect();
        if(el.hidden||style.display==='none'||style.visibility==='hidden'||box.height<8||box.width<main.clientWidth*.85)continue;
        // The last full-width child can be the actual painted bottom of a wrapper.
        let tail=el;
        for(let depth=0;depth<4;depth++){
          const rect=tail.getBoundingClientRect();
          const child=[...tail.children].reverse().find(c=>{
            const b=c.getBoundingClientRect(),s=getComputedStyle(c);
            return !c.hidden&&s.display!=='none'&&s.visibility!=='hidden'&&b.height>=8&&b.width>=rect.width*.95&&Math.abs(b.bottom-rect.bottom)<2;
          });
          if(!child)break;tail=child;
        }
        return tail;
      }
      return null;
    };
    const sync = () => {
      const el=previous(),color=el&&painted(el);
      let soft=false;
      if(color){
        const [r,g,b]=color,mean=(r+g+b)/3,spread=Math.max(r,g,b)-Math.min(r,g,b);
        if(document.documentElement.dataset.theme!=='dark'){
          // White (including near-white) stays unchanged; neutral cool gray gets a seam.
          soft=mean>=190&&mean<250&&spread<=28;
        }else{
          // Compare against the page's actual canvas and paper colors, not light-theme RGB.
          const probe=document.createElement('span');probe.style.cssText='position:absolute;width:0;height:0;pointer-events:none;visibility:hidden';
          main.append(probe);
          const read=value=>{probe.style.backgroundColor=value;return rgba(getComputedStyle(probe).backgroundColor)};
          const canvas=read('var(--canvas)'),paper=read('var(--paper)');
          probe.remove();
          const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
          if(canvas&&paper&&canvas[3]>.99&&paper[3]>.99&&distance(canvas.slice(0,3),paper)>2){
            soft=distance(color,canvas)<distance(color,paper)&&distance(color,canvas)<45;
          }else soft=!!el.closest('.section-soft,.section-gray,.section-grey,.section.alt,.section.soft');
        }
      }
      // Known page-level override for a deliberately gray section; otherwise use the painted background.
      const explicit=el?.closest('[data-sc-preceding]')?.dataset.scPreceding;
      if(explicit==='soft'||explicit==='white')soft=explicit==='soft';
      section.toggleAttribute('data-sc-after-soft',soft);
      section.setAttribute('data-sc-transition-ready','');
    };
    sync();
    new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme','class']});
    if(typeof ResizeObserver==='function'){const observer=new ResizeObserver(sync);observer.observe(main);}
    else window.addEventListener('resize',sync,{passive:true});
    window.addEventListener('load',sync,{once:true});
  };

  const install = () => {
    const main = document.querySelector('main');
    const footer = document.querySelector('footer.footer');
    if (!main || !footer || main.querySelector('.site-consultation')) return;

    // The homepage already contains the canonical form and should not get a duplicate.
    if (main.querySelector('.contact-area #contact-form')) return;

    const page = (location.pathname.split('/').pop() || '').toLowerCase();
    const supportPage = /^(support(?:-|\.html)|faq\.html|contacts\.html|privacy-policy\.html|cookie-policy\.html|requisites\.html|training\.html|partners\.html|migration-progress\.html)/.test(page);
    const sections = [...main.querySelectorAll('section')];
    const last = sections.at(-1);
    let oldAnchor = '';
    if (last && !supportPage) {
      const heading = (last.querySelector('h2')?.textContent || '').trim();
      const kind = `${last.id} ${last.className}`;
      const looksLikeRequest = /подбер|конфигураци|нужна|нужен|обсудить|свяжитесь|подключение|заявк/i.test(heading)
        || /(?:^|[\s_-])(?:request|contact|consultation|callback|inquiry)(?:$|[\s_-])/i.test(kind);
      const hasSalesAction = !!last.querySelector('a[href^="mailto:sales@mdis.ru"], form');
      if (looksLikeRequest && hasSalesAction) {
        // Preserve any deep links to the former request section and leave its
        // markup intact for existing page scripts, while showing one unified CTA.
        oldAnchor = last.id && last.id !== 'site-consultation' ? last.id : '';
        if (oldAnchor) last.removeAttribute('id');
        last.hidden = true;
        last.inert = true;
        last.setAttribute('aria-hidden', 'true');
        last.style.setProperty('display', 'none', 'important');
      }
    }

    const section = document.createElement('section');
    section.className = 'site-consultation';
    section.id = 'site-consultation';
    section.setAttribute('aria-labelledby', 'site-consultation-heading');
    section.innerHTML = `
      ${oldAnchor ? `<span class="sc-anchor" id="${oldAnchor}"></span>` : ''}
      <div class="sc-wrap"><div class="sc-panel">
        <div>
          <p class="sc-eyebrow">Консультация инженера</p>
          <h2 id="site-consultation-heading">Подберём конфигурацию под&nbsp;вашу задачу</h2>
          <p class="sc-text">Укажите типы подключаемых линий, приблизительное количество каналов и&nbsp;требования к&nbsp;записи. Специалисты МДИС помогут определить возможный состав системы.</p>
          <div class="sc-links"><a href="tel:+74957833379">+7 (495) 783-33-79</a><a href="mailto:sales@mdis.ru">sales@mdis.ru</a></div>
        </div>
        <form class="sc-form" id="site-consultation-form">
          <label class="sc-field">Компания<input type="text" name="company" autocomplete="organization" placeholder="Название организации"></label>
          <label class="sc-field">Ваше имя<input type="text" name="name" autocomplete="name" placeholder="Как к вам обращаться"></label>
          <label class="sc-field sc-field-wide">Email для&nbsp;связи<input type="email" name="email" autocomplete="email" required placeholder="name@company.ru"></label>
          <label class="sc-field sc-field-wide">Задача<textarea name="task" required placeholder="Например: 64 канала, резервирование, доступ к архиву"></textarea></label>
          <button type="submit">Подготовить письмо инженеру</button>
          <p class="sc-note">Форма не&nbsp;передаёт данные на&nbsp;сервер. Кнопка откроет почтовую программу с&nbsp;подготовленным письмом. Для&nbsp;отправки потребуется подтвердить отправку в&nbsp;почтовом приложении.</p>
        </form>
      </div></div>`;
    main.append(section);
    installTransition(section);
    const form = section.querySelector('#site-consultation-form');
    form.addEventListener('submit', event => {
      event.preventDefault();
      if (!form.reportValidity()) return;
      const data = new FormData(form);
      const lines = ['Здравствуйте!', '',
        'Компания: ' + String(data.get('company') || '').trim(),
        'Имя: ' + String(data.get('name') || '').trim(),
        'Email: ' + String(data.get('email') || '').trim(), '',
        'Задача:', String(data.get('task') || '').trim()];
      window.location.href = 'mailto:sales@mdis.ru?subject=' +
        encodeURIComponent('Запрос с сайта Phantom') + '&body=' + encodeURIComponent(lines.join('\n'));
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install, {once:true});
  else install();
})();