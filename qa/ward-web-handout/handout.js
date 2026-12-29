// Official hymn title/number metadata only. No music assets are loaded or embedded.
const wardHymnOfficialMap=__WARD_HYMN_MAP__;
const wardHymnLangCodes=["eng","tgl","ceb","bik"];
const wardHymnEditionNames=["English","Tagalog","Cebuano","Bikol (Bicolano)"];
const wardHymnLinkNotice=["Open on Church website","Buksan sa website ng Simbahan","Ablihi sa website sa Simbahan","Buksa sa website kan Simbahan"];
function wardHymnNormalize(v){return String(v??"").normalize("NFKC").replace(/[’‘]/g,"'").replace(/\s+/g," ").trim().toLowerCase()}
function wardOfficialHymnURL(number,title,edition){
  const num=String(number??"").trim(),name=wardHymnNormalize(title);
  if(!/^\d{1,4}$/.test(num)||!name||!Number.isInteger(edition)||edition<0||edition>3)return "";
  if(edition===3){
    const matches=bikolManifest.entries.filter(row=>String(row.number)===num&&wardHymnNormalize(row.title)===name);
    return matches.length===1&&/^https:\/\/www\.churchofjesuschrist\.org\/study\/manual\/hymns-and-childrens-songs\/[a-z0-9-]+\?lang=bik$/.test(matches[0].source)?matches[0].source:"";
  }
  ha(); // Existing shipped catalogue; initialized idempotently.
  const matches=ma.filter(row=>row[edition]&&String(row[edition][0])===num&&wardHymnNormalize(row[edition][1])===name);
  if(matches.length!==1)return "";
  const lang=wardHymnLangCodes[edition],table=wardHymnOfficialMap.links[lang];
  if(!Object.hasOwn(table,num))return "";
  const [book,slug]=table[num],bookPath=wardHymnOfficialMap.bookCodes[book];
  return ["manual/hymns","music/hymns-for-home-and-church"].includes(bookPath)&&/^[a-z0-9-]+$/.test(slug)?"https://www.churchofjesuschrist.org/study/"+bookPath+"/"+slug+"?lang="+lang:"";
}
function wardHymnAnchor(jsx,text,url,lang){
  return url?jsx.jsx("a",{className:"ward-hymn-link",href:url,target:"_blank",rel:"noopener noreferrer",referrerPolicy:"no-referrer","aria-label":text+" ("+(wardHymnLinkNotice[lang]||wardHymnLinkNotice[0])+")",children:text}):text;
}
function wardLocalHymn(jsx,item,lang,text){
  if(![2,5,10].includes(item.k))return text;
  const h=ee(item,lang);
  return wardHymnAnchor(jsx,text,wardOfficialHymnURL(h.number,h.title,h.editionIndex),lang);
}
function wardSharedHymn(jsx,label,text,lang,isScript){
  if(isScript||!Number.isInteger(lang)||lang<0||lang>3)return text;
  const labels=[["Opening hymn","Sacrament hymn","Closing hymn"],["Pambungad na himno","Himno ng sakramento","Pangwakas na himno"],["Pangbukas nga himno","Himno sa sakramento","Panapos nga himno"],[bikolDraft.strings.openingHymn,bikolDraft.strings.sacramentHymn,bikolDraft.strings.closingHymn]];
  if(!labels[lang].includes(label)||typeof text!=="string")return text;
  const parts=text.split(" · ");let edition=lang;
  if(parts.length===3){edition=wardHymnEditionNames.indexOf(parts.shift());if(edition<0)return text}
  if(parts.length!==2||!/^#\d{1,4}$/.test(parts[0]))return text;
  return wardHymnAnchor(jsx,text,wardOfficialHymnURL(parts[0].slice(1),parts[1],edition),lang);
}
// A viewport-sized read-only dialog: original React paper and program state stay intact.
const wardHandoutWords=[
  ["Fullscreen handout","Close","Zoom out","Fit","Zoom in","Handout preview"],
  ["Buong screen na polyeto","Isara","Paliitin","Iakma","Palakihin","Preview ng polyeto"],
  ["Tibuok screen nga handout","Sirado","Pagamya","Ipahaom","Padak-a","Handout preview"],
  ["Bilog na screen na handout","Isara","Paliiton","Iangay","Padakuon","Handout preview"]
];
let wardFullscreenDialog=null;
const wardTapStarts=new WeakMap(),wardLastTaps=new WeakMap();
function wardIsInteractive(target){return !!target?.closest?.("a,button,input,select,textarea,[role=button]")}
function wardHandoutProps(){
  return {"data-ward-handout":"true",
    onDoubleClick:event=>{if(!wardIsInteractive(event.target))wardOpenFullscreen(event.currentTarget)},
    onPointerDown:event=>{if(event.pointerType==="touch"&&!wardIsInteractive(event.target))wardTapStarts.set(event.currentTarget,{id:event.pointerId,x:event.clientX,y:event.clientY,time:performance.now()})},
    onPointerUp:event=>{
      const article=event.currentTarget,start=wardTapStarts.get(article);
      wardTapStarts.delete(article);
      if(event.pointerType!=="touch"||!start||start.id!==event.pointerId||wardIsInteractive(event.target)||Math.hypot(event.clientX-start.x,event.clientY-start.y)>15||performance.now()-start.time>300){wardLastTaps.delete(article);return}
      const prev=wardLastTaps.get(article),now=performance.now();
      if(prev&&now-prev.time<400&&Math.hypot(event.clientX-prev.x,event.clientY-prev.y)<35){
        wardLastTaps.delete(article);wardOpenFullscreen(article);
      }else wardLastTaps.set(article,{time:now,x:event.clientX,y:event.clientY});
    },
    onPointerCancel:event=>{wardTapStarts.delete(event.currentTarget);wardLastTaps.delete(event.currentTarget)}
  };
}
function wardFullscreenButton(jsx,lang,findPaper){
  const title=(wardHandoutWords[lang]||wardHandoutWords[0])[0];
  return jsx.jsx("button",{type:"button",className:"ward-fullscreen-trigger","aria-label":title,onClick:()=>wardOpenFullscreen(findPaper()),children:title});
}
function wardOpenFullscreen(article){
  if(!article||!article.isConnected||wardFullscreenDialog)return;
  const lang=["en","tl","ceb","bik"].indexOf(article.lang),words=wardHandoutWords[lang]||wardHandoutWords[0];
  const active=document.activeElement,priorScroll=[window.scrollX,window.scrollY],priorOverflow=document.body.style.overflow;
  const d=document.createElement("dialog");wardFullscreenDialog=d;d.className="ward-fullscreen-handout";
  d.setAttribute("aria-label",words[5]);d.setAttribute("aria-modal","true");
  const toolbar=document.createElement("div"),stage=document.createElement("div"),size=document.createElement("div");
  toolbar.className="ward-fullscreen-toolbar";stage.className="ward-fullscreen-stage";size.className="ward-fullscreen-paper-size";
  stage.tabIndex=0;stage.setAttribute("aria-label",words[5]);stage.append(size);
  const paper=article.cloneNode(true);paper.removeAttribute("data-ward-handout");paper.classList.add("ward-fullscreen-paper");
  paper.querySelectorAll("[id]").forEach(el=>el.removeAttribute("id"));paper.removeAttribute("id");
  // The paper is reflowed at a stable paper width before fitting; no cropping or text mutation.
  const width=article.classList.contains("half")?500:700;
  paper.style.width=width+"px";paper.style.maxWidth="none";size.append(paper);
  const title=document.createElement("strong");title.textContent=words[5];title.className="ward-fullscreen-title";toolbar.append(title);
  let zoom=1,fitScale=1,closed=false,historyAdded=false,historyClosing=false;
  const info=document.createElement("span");info.className="ward-fullscreen-zoom-level";info.setAttribute("aria-live","polite");
  function button(label,caption,action){const b=document.createElement("button");b.type="button";b.textContent=caption;b.setAttribute("aria-label",label);b.addEventListener("click",action);toolbar.append(b);return b}
  function layout(){
    if(closed)return;
    const height=Math.max(1,paper.offsetHeight),screenW=Math.max(1,stage.clientWidth-24),screenH=Math.max(1,stage.clientHeight-24);
    fitScale=Math.min(1,screenW/width,screenH/height);
    const scale=fitScale*zoom;
    size.style.width=Math.ceil(width*scale)+"px";size.style.height=Math.ceil(height*scale)+"px";
    size.style.marginTop=Math.max(12,(stage.clientHeight-height*scale)/2)+"px";
    paper.style.transform="scale("+scale+")";
    info.textContent=Math.round(zoom*100)+"%";minus.disabled=zoom<=1;plus.disabled=zoom>=4;
  }
  function scaleTo(v){zoom=Math.max(1,Math.min(4,v));layout()}
  const minus=button(words[2],"−",()=>scaleTo(zoom/1.25));
  const reset=button(words[3],words[3],()=>{scaleTo(1);stage.scrollLeft=0;stage.scrollTop=0});
  const plus=button(words[4],"+",()=>scaleTo(zoom*1.25));
  toolbar.append(info);
  const closeButton=button(words[1],words[1]+" ×",()=>close(true));closeButton.className="ward-fullscreen-close";
  d.append(toolbar,stage);document.body.append(d);
  function cleanup(){
    if(closed)return;closed=true;
    window.removeEventListener("popstate",pop);window.removeEventListener("resize",layout);
    window.visualViewport?.removeEventListener("resize",layout);
    resizeObserver?.disconnect();
    if(d.open)d.close();d.remove();wardFullscreenDialog=null;document.body.style.overflow=priorOverflow;
    window.scrollTo(...priorScroll);
    const target=active&&active!==document.body&&active.isConnected?active:document.querySelector(".ward-fullscreen-trigger");
    target?.focus({preventScroll:true});
  }
  function pop(){cleanup()}
  function close(back){
    if(closed||historyClosing)return;
    if(back&&historyAdded&&history.state?.wardHandoutFullscreen){
      historyClosing=true;history.back();
      setTimeout(()=>{if(!closed)cleanup()},300);return;
    }cleanup();
  }
  let resizeObserver=null;
  try{d.showModal()}catch{cleanup();return}
  document.body.style.overflow="hidden";
  try{history.pushState({...history.state,wardHandoutFullscreen:true},"",location.href);historyAdded=true}catch{}
  window.addEventListener("popstate",pop);window.addEventListener("resize",layout);window.visualViewport?.addEventListener("resize",layout);
  if("ResizeObserver" in window){resizeObserver=new ResizeObserver(layout);resizeObserver.observe(paper);resizeObserver.observe(stage)}
  d.addEventListener("cancel",event=>{event.preventDefault();close(true)});
  d.addEventListener("close",()=>{if(!closed)close(true)});
  d.addEventListener("keydown",event=>{
    if(event.key==="+"||event.key==="="){event.preventDefault();scaleTo(zoom*1.25)}
    else if(event.key==="-"){event.preventDefault();scaleTo(zoom/1.25)}
    else if(event.key==="0"){event.preventDefault();scaleTo(1)}
  });
  // Native touch/pinch handling on the zoom surface, leaving hymn links tappable.
  let gesture=null;const dist=(a,b)=>Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  stage.addEventListener("touchstart",event=>{
    if(event.touches.length===2)gesture={kind:"pinch",distance:dist(...event.touches),zoom};
    else if(event.touches.length===1)gesture={kind:"pan",x:event.touches[0].clientX,y:event.touches[0].clientY,left:stage.scrollLeft,top:stage.scrollTop};
  },{passive:true});
  stage.addEventListener("touchmove",event=>{
    if(event.touches.length===2){
      if(gesture?.kind!=="pinch")gesture={kind:"pinch",distance:dist(...event.touches),zoom};
      if(gesture.distance>0){event.preventDefault();scaleTo(gesture.zoom*dist(...event.touches)/gesture.distance)}
    }else if(event.touches.length===1&&gesture?.kind==="pan"){
      const dx=event.touches[0].clientX-gesture.x,dy=event.touches[0].clientY-gesture.y;
      if(Math.hypot(dx,dy)>4){event.preventDefault();stage.scrollLeft=gesture.left-dx;stage.scrollTop=gesture.top-dy}
    }
  },{passive:false});
  stage.addEventListener("touchend",()=>{gesture=null});stage.addEventListener("touchcancel",()=>{gesture=null});
  layout();requestAnimationFrame(()=>{layout();closeButton.focus({preventScroll:true})});
}
