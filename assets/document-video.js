/* Original MDIS videos only; no external player or autoplay. */
(() => {
"use strict";
const allowed=new Set([
 "https://mdis.ru/upload/iblock/c92/c92d52d725a8b52f6388e629b0c1d53e.mp4",
 "https://mdis.ru/upload/iblock/698/698df4b84c9601a56bd472681149a94c.mp4"
]);
if(typeof HTMLDialogElement==="undefined"||typeof HTMLDialogElement.prototype.showModal!=="function")return;
let dialog,video,title,close,fallback,error,opener;
const element=(tag,cls,text)=>{const node=document.createElement(tag);node.className=cls;if(text!==undefined)node.textContent=text;return node;};
function mount(){
 if(dialog)return;
 dialog=element("dialog","document-video-dialog");dialog.setAttribute("aria-labelledby","document-video-title");
 const head=element("div","document-video-head");title=element("h2","document-video-title");title.id="document-video-title";
 close=element("button","document-video-close","×");close.type="button";close.setAttribute("aria-label","Закрыть видео");close.autofocus=true;head.append(title,close);
 video=element("video","document-video-player");video.controls=true;video.preload="metadata";video.playsInline=true;video.setAttribute("aria-label","Видеоинструкция");
 error=element("span","document-video-error","");error.setAttribute("role","status");fallback=element("a","document-video-original","Открыть исходное видео");const help=element("p","document-video-fallback");help.append(error,fallback);
 dialog.append(head,video,help);document.body.append(dialog);
 close.addEventListener("click",()=>dialog.close());
 dialog.addEventListener("click",event=>{if(event.target!==dialog)return;const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();});
 dialog.addEventListener("close",()=>{video.pause();video.removeAttribute("src");video.load();document.documentElement.classList.remove("document-video-open");if(opener?.isConnected)opener.focus({preventScroll:true});opener=null;});
 video.addEventListener("error",()=>{if(dialog.open)error.textContent="Не удалось воспроизвести видео. ";});
}
document.addEventListener("click",event=>{
 if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
 const link=event.target.closest?.("a[data-document-video]");if(!link||!allowed.has(link.href))return;
 mount();if(dialog.open)return;
 opener=link;title.textContent=link.closest("article")?.querySelector("h3")?.textContent?.trim()||link.dataset.videoTitle||link.textContent.trim();
 error.textContent="";fallback.href=link.href;
 try{dialog.showModal();}catch(e){opener=null;return;}
 event.preventDefault();document.documentElement.classList.add("document-video-open");video.src=link.href;close.focus({preventScroll:true});
});
})();
