/* Support request: local draft adapter until approved production transport. */
(() => {
  "use strict";
  const form=document.getElementById("support-request-form");
  if(!form)return;
  const fields=document.getElementById("sr-fields");
  const topic=document.getElementById("sr-topic");
  const status=document.getElementById("sr-status");
  const fallback=document.getElementById("sr-fallback");
  const draftText=document.getElementById("sr-draft-text");
  const copy=document.getElementById("sr-copy");
  const updateNote=document.getElementById("sr-update-note");
  const consent=document.getElementById("sr-consent");
  const textFields=[
    ["name","Имя"],["organization","Организация"],["email","Email"],["phone","Телефон"],
    ["product","Продукт"],["version","Версия Phantom"],["os","Операционная система"],
    ["topic","Тип обращения"],["description","Описание проблемы или вопроса"],
    ["model","Модель регистратора"],["board","Тип / модель платы"],["lines","Типы линий"],
    ["pbx","АТС / версия"],["since","Когда появилась"],["changes","Что изменилось перед появлением"],
    ["error","Сообщение об ошибке"]
  ];
  function makeDraft(){
    const data=new FormData(form);
    const lines=["Здравствуйте!","","Прошу рассмотреть обращение в техническую поддержку МЦКРС «Фантом».",""];
    for(const [name,label] of textFields){
      const control=form.elements.namedItem(name);
      const raw=String(data.get(name)??"").trim();
      const value=raw&&control instanceof HTMLSelectElement?control.selectedOptions[0].textContent.trim():raw;
      if(value)lines.push(label+": "+value);
    }
    lines.push("","Согласие на обработку персональных данных для рассмотрения обращения: дано.","Редакция согласия: "+consent.value+".");
    const subject=topic.value==="update"?"Обновление ПО Phantom":"Техническая поддержка МЦКРС «Фантом»";
    const body=lines.join("\r\n");
    return {subject,body,href:"mailto:support@mdis.ru?subject="+encodeURIComponent(subject)+"&body="+encodeURIComponent(body)};
  }
  function resetResult(){fallback.hidden=true;draftText.value="";status.hidden=true;status.textContent="";}
  function syncTopic(){updateNote.hidden=topic.value!=="update";}
  form.addEventListener("input",event=>{if(event.target!==draftText){resetResult();if(event.target.name==="name"||event.target.name==="description")event.target.setCustomValidity("");}});
  topic.addEventListener("change",syncTopic);
  copy.addEventListener("click",async()=>{
    try{await navigator.clipboard.writeText(draftText.value);status.textContent="Текст обращения скопирован.";}
    catch(error){draftText.focus();draftText.select();status.textContent="Выделенный текст можно скопировать вручную.";}
    status.hidden=false;
  });
  form.addEventListener("submit",event=>{
    event.preventDefault();
    resetResult();
    for(const name of ["name","description"]){
      const control=form.elements.namedItem(name);
      control.setCustomValidity(control.value.trim()?"":"Заполните это поле.");
    }
    if(!form.reportValidity()||!consent.checked)return;
    const draft=makeDraft();
    // Long mailto URLs are not reliable in every operating system.
    if(draft.href.length>6000){
      draftText.value="Тема: "+draft.subject+"\n\n"+draft.body;
      fallback.hidden=false;
      draftText.focus();
      status.textContent="Скопируйте текст обращения и отправьте его на support@mdis.ru.";
      status.hidden=false;
      return;
    }
    status.textContent="Подтвердите отправку обращения в почтовом приложении.";
    status.hidden=false;
    window.location.href = draft.href;
  });
  syncTopic();
  fields.disabled=false;
})();
