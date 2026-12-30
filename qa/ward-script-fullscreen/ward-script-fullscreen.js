/* Read-only local Script preview reader. Operates only on the visible authenticated-by-owner
   local program's existing Script DOM, never on share links, the public view or Conduct. */
(()=>{
 "use strict";
 const ROOT="#root",SELECTOR=ROOT+" .preview-layout",className="ward-script-fullscreen-trigger";
 const MIN=.85,MAX=1.6,STEP=.15;
 const words={
  en:{open:"Fullscreen script",script:"Script",back:"Back",close:"Close",small:"Decrease text size",large:"Increase text size",size:"Text size",read:"Reading mode",scroll:"Scroll to read the full script",language:"English"},
  tl:{open:"Buong screen na iskrip",script:"Iskrip",back:"Bumalik",close:"Isara",small:"Liitan ang teksto",large:"Palakihin ang teksto",size:"Laki ng teksto",read:"Pagbasa",scroll:"Mag-scroll para mabasa ang buong iskrip",language:"Tagalog"},
  ceb:{open:"Tibuok screen nga iskrip",script:"Iskrip",back:"Balik",close:"Sirad-i",small:"Gamay nga teksto",large:"Dako nga teksto",size:"Gidak-on sa teksto",read:"Pagbasa",scroll:"I-scroll aron mabasa ang tibuok iskrip",language:"Cebuano"},
  bik:{open:"Bilog na screen na iskrip",script:"Iskrip",back:"Balik",close:"Isara",small:"Paliiton an teksto",large:"Padakuon an teksto",size:"Kadakulon kan teksto",read:"Pagbasa",scroll:"Mag-scroll para mabasa an bilog na iskrip",language:"Bikol"}
 };
 const loc=s=>(String(s||"").toLowerCase()==="fil"?"tl":String(s||"").toLowerCase().split("-")[0]);
 const getWords=s=>words[loc(s)]||words.en;
 const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
 const text=n=>n?.textContent||"";
 let active=null,scheduled=false;
 function visibleScript(){
  const layout=document.querySelector(SELECTOR),card=layout?.querySelector(":scope > .preview-control-card"),tabs=card?.querySelector(":scope > .preview-mode-tabs");
  const list=tabs?Array.from(tabs.querySelectorAll(":scope > button")):[];
  if(list.length!==3||list[0].getAttribute("aria-pressed")!=="true"||list.slice(1).some(b=>b.getAttribute("aria-pressed")==="true"))return null;
  const article=layout.querySelector(":scope > article");
  if(!article||article.hasAttribute("data-ward-handout")||!article.isConnected)return null;
  return {layout,article,card,lang:loc(article.lang)||"en"};
 }
 function rowsOf(article){
  // Legacy sections are direct children; new paper layouts wrap them each once.
  return Array.from(article.querySelectorAll(":scope > section, :scope > .ward-paper-body > .ward-paper-item > section")).map(s=>({
   label:text(s.querySelector(":scope > b")),
   cue:text(s.querySelector(":scope > em.cue")),
   body:text(s.querySelector(":scope > div")),
   notes:Array.from(s.querySelectorAll(":scope > em:not(.cue)")).map(text).join("\n")
  }));
 }
 function headingOf(article){
  const modern=article.querySelector(":scope > header.paper-heading"),legacy=article.querySelector(":scope > center"),head=modern||legacy;
  if(!head)return {title:"",meta:[]};
  const title=text(head.querySelector("h2"));
  if(modern){
   const meta=Array.from(modern.querySelectorAll(".paper-church-name,.paper-ward-name,.paper-stake-name,.paper-date-meta,.attendance-output,.paper-meta-block > small")).map(text).filter(Boolean);
   return {title,meta};
  }
  const meta=Array.from(legacy.childNodes).filter(n=>n.nodeType===3||n.nodeType===1&&n.tagName!=="H2").map(text);
  // Adjacent date/time text nodes form the original single metadata line.
  const lines=[];let pending="";
  for(const n of legacy.childNodes){
   if(n.nodeType===3)pending+=n.textContent;
   else{if(pending.trim()){lines.push(pending);pending=""}if(n.nodeType===1&&n.tagName!=="H2"&&n.textContent)lines.push(n.textContent)}
  }
  if(pending.trim())lines.push(pending);
  return {title,meta:lines.length?lines:meta.filter(Boolean)};
 }
 function recordScroll(node){
  const parts=[];
  for(let p=node?.parentElement;p;p=p.parentElement)if(p.scrollHeight>p.clientHeight||p.scrollWidth>p.clientWidth)parts.push([p,p.scrollLeft,p.scrollTop]);
  return {x:window.scrollX,y:window.scrollY,parts};
 }
 function restoreScroll(saved){for(const [p,x,y] of saved.parts)if(p.isConnected)p.scrollTo(x,y);window.scrollTo(saved.x,saved.y)}
 function control(label,visual,action,id){
  const b=el("button","ward-script-control",visual);b.type="button";b.setAttribute("aria-label",label);if(id)b.id=id;b.addEventListener("click",action);return b;
 }
 function close(restore=true){
  const a=active;if(!a)return;active=null;
  a.dialog.removeEventListener("close",a.onClose);
  if(a.dialog.open&&typeof a.dialog.close==="function")a.dialog.close();
  a.dialog.remove();
  document.body.style.overflow=a.priorOverflow;
  if(a.fallback&&a.root)a.root.inert=a.priorInert;
  if(restore&&a.source.isConnected){a.trigger?.focus({preventScroll:true});restoreScroll(a.scroll);requestAnimationFrame(()=>restoreScroll(a.scroll))}
 }
 function open(trigger){
  const v=visibleScript();if(!v||!v.card.contains(trigger)||active||document.querySelector("dialog[open]"))return;
  const {article,lang}=v,w=getWords(lang),head=headingOf(article),rows=rowsOf(article);
  const dialog=el("dialog","ward-script-reader");dialog.id="ward-script-reader";dialog.lang=lang;dialog.setAttribute("aria-labelledby","ward-script-reader-title");dialog.setAttribute("aria-modal","true");
  const toolbar=el("div","ward-script-toolbar"),left=el("div","ward-script-left");
  left.append(control(w.back,"‹",()=>close(),"ward-script-reader-back"));
  const title=el("h2","ward-script-toolbar-title",w.script);title.id="ward-script-reader-title";left.append(title);
  const sizeGroup=el("div","ward-script-size-group"),stage=el("div","ward-script-stage");stage.tabIndex=0;
  stage.setAttribute("role","region");stage.setAttribute("aria-label",w.read);
  const content=el("div","ward-script-content"),header=el("header","ward-script-heading");
  header.append(el("h1","",head.title||w.script));for(const m of head.meta)header.append(el("p","ward-script-meta",m));
  header.append(el("p","ward-script-eyebrow",w.read+" · "+w.language));
  content.append(header);
  rows.forEach((r,i)=>{
   const s=el("section","ward-script-row"),h=el("div","ward-script-row-heading");
   const badge=el("span","ward-script-number",String(i+1).padStart(2,"0"));badge.setAttribute("aria-hidden","true");
   h.append(badge,el("h2","",r.label));s.append(h);
   if(r.cue)s.append(el("p","ward-script-cue",r.cue));
   s.append(el("p","ward-script-body",r.body));
   if(r.notes)s.append(el("p","ward-script-notes",r.notes));
   content.append(s);
  });
  stage.append(content);
  let scale=1;
  const value=el("span","ward-script-scale","100%");value.setAttribute("aria-live","polite");value.setAttribute("aria-label",w.size+" 100%");
  const small=control(w.small,"A−",()=>resize(-STEP),"ward-script-text-smaller"),large=control(w.large,"A+",()=>resize(STEP),"ward-script-text-larger");
  function resize(delta){
   // Preserve reading position approximately by the topmost visible block
   // rather than forcing the reader back to its first item.
   const top=stage.getBoundingClientRect().top;
   const anchor=Array.from(content.children).find(n=>n.getBoundingClientRect().bottom>top+4);
   const relative=anchor?anchor.getBoundingClientRect().top-top:0;
   scale=Math.round(Math.max(MIN,Math.min(MAX,scale+delta))*100)/100;
   dialog.style.setProperty("--ward-script-scale",String(scale));
   const n=Math.round(scale*100)+"%";value.textContent=n;value.setAttribute("aria-label",w.size+" "+n);
   small.disabled=scale<=MIN;large.disabled=scale>=MAX;
   if(anchor)stage.scrollTop+=anchor.getBoundingClientRect().top-top-relative;
  }
  sizeGroup.append(small,value,large);const closeButton=control(w.close,"× "+w.close,()=>close(),"ward-script-reader-close");
  toolbar.append(left,sizeGroup,closeButton);dialog.append(toolbar,stage,el("div","ward-script-footer",w.scroll+" ↓"));
  const root=document.querySelector(ROOT),priorOverflow=document.body.style.overflow,scroll=recordScroll(trigger),priorInert=root?.inert||false;
  const a={dialog,source:article,trigger,root,priorOverflow,scroll,priorInert,fallback:false,onClose:()=>close()};
  active=a;document.body.append(dialog);document.body.style.overflow="hidden";
  dialog.addEventListener("close",a.onClose);
  dialog.addEventListener("cancel",e=>{e.preventDefault();close()});
  dialog.addEventListener("keydown",e=>{if(e.key==="Escape"){e.preventDefault();close()}});
  try{dialog.showModal()}catch{a.fallback=true;dialog.setAttribute("open","");dialog.setAttribute("role","dialog");if(root)root.inert=true}
  dialog.querySelector("#ward-script-reader-close")?.focus({preventScroll:true});
 }
 function sync(){
  scheduled=false;
  const v=visibleScript();
  if(active&&(!v||v.article!==active.source))close(false);
  // Do not leave a Script trigger in Agenda, Handout, Conduct or on other routes.
  for(const b of document.querySelectorAll("."+className))if(!v||b.parentElement!==v.card)b.remove();
  if(!v)return;
  const label=getWords(document.documentElement.lang||v.lang).open;
  let b=v.card.querySelector(":scope > ."+className);
  if(!b){
   b=el("button",className,label);b.type="button";b.addEventListener("click",()=>open(b));b.setAttribute("aria-label",label);
   const toolbar=v.card.querySelector(":scope > .preview-toolbar");
   if(toolbar)toolbar.after(b);else v.card.append(b);
  }else if(b.textContent!==label){b.textContent=label;b.setAttribute("aria-label",label)}
 }
 function queue(){if(!scheduled){scheduled=true;requestAnimationFrame(sync)}}
 function start(){const root=document.querySelector(ROOT);if(!root)return;const ob=new MutationObserver(queue);ob.observe(root,{subtree:true,childList:true,attributes:true,attributeFilter:["aria-pressed","lang"]});queue();window.addEventListener("pagehide",()=>close(false));}
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
