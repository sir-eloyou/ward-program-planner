(()=>{
 "use strict";
 const repoPath="/sir-eloyou/ward-program-planner/releases/download/";
 const tagPattern=/^v\d{1,3}\.\d{1,3}\.\d{1,3}-rn-preview\.\d{1,3}$/;
 const assetName="Ward-Planner-React-Native.apk";
 const priorTag="v0.2.4-rn-preview.1",publishedTag="v0.2.5-rn-preview.1",publishedBytes=__APK_BYTES__;
 const releasePrefix="https://github.com/sir-eloyou/ward-program-planner/releases/tag/";
 let result=null, requested=false;
 function currentLink(){
  const section=document.getElementById("android-download");
  const link=section?.querySelector("a.apk-download");
  if(!link)return null;
  let u;try{u=new URL(link.href)}catch{return null}
  if(u.origin!=="https://github.com"||!u.pathname.startsWith(repoPath)||u.search||u.hash)return null;
  const pieces=u.pathname.slice(repoPath.length).split("/");
  if(pieces.length!==2||!tagPattern.test(pieces[0])||pieces[1]!==assetName)return null;
  // This exact deployed revision upgrades only the verified prior main link.
  if(pieces[0]===priorTag){link.href="https://github.com"+repoPath+publishedTag+"/"+assetName;return {section,link,tag:publishedTag};}
  return {section,link,tag:pieces[0]};
 }
 function setText(el,value){if(el.textContent!==value)el.textContent=value}
 function restoreOriginal(active){
  const {section,link,tag}=active;
  // Preserve the real React section/rows and existing CSS. Only the primary
  // link needs an explicit original-size box after shortening its text.
  if(!document.getElementById("apk-counter-original-size")){
   const style=document.createElement("style");style.id="apk-counter-original-size";
   style.textContent="#root footer:has(> .planner-footer-contact)>svg.lucide-cloud-off{display:none!important}#android-download{width:min(100%,430px);box-sizing:border-box}#android-download .apk-download{width:min(100%,392px);max-width:100%;box-sizing:border-box;min-height:45px;display:flex;align-items:center;justify-content:center;gap:10px;text-align:center}#android-download .apk-download svg{width:23px;height:23px;flex:0 0 23px}@media(max-width:550px){#android-download{width:calc(100% - 28px);margin-left:auto;margin-right:auto}#android-download .apk-download{min-height:64px}}";
   document.head.append(style);
  }
  if(!link.querySelector("svg[data-android-icon]")||link.textContent!=="Download Android app"){
   const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
   svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("aria-hidden","true");svg.setAttribute("focusable","false");svg.setAttribute("data-android-icon","true");
   const path=document.createElementNS(svg.namespaceURI,"path");path.setAttribute("fill","currentColor");path.setAttribute("d","M5.2 8.5c.6-1.9 1.8-3.3 3.2-4.2L6.7 1.8l1.1-.7 1.8 2.6a8 8 0 0 1 4.8 0l1.8-2.6 1.1.7-1.7 2.5a7.2 7.2 0 0 1 3.2 4.2H5.2zm-.7 1.2h15v8.1a1.5 1.5 0 0 1-1.5 1.5h-1v2.3a1.2 1.2 0 0 1-2.4 0v-2.3H9.4v2.3a1.2 1.2 0 0 1-2.4 0v-2.3H6a1.5 1.5 0 0 1-1.5-1.5V9.7zM1.5 11a1.2 1.2 0 0 1 2.4 0v5a1.2 1.2 0 0 1-2.4 0v-5zm18.6 0a1.2 1.2 0 0 1 2.4 0v5a1.2 1.2 0 0 1-2.4 0v-5z");
   svg.append(path);for(const x of [8.8,15.2]){const eye=document.createElementNS(svg.namespaceURI,"circle");eye.setAttribute("cx",x);eye.setAttribute("cy","6.4");eye.setAttribute("r",".8");eye.setAttribute("fill","#173f60");svg.append(eye)}
   const label=document.createElement("span");label.textContent="Download Android app";link.replaceChildren(svg,label);
  }
  const rows=Array.from(section.children).filter(el=>el.tagName==="DIV"&&!el.hasAttribute("data-apk-download-count"));
  const meta=rows.find(el=>Array.from(el.querySelectorAll("a")).some(a=>/^(Release (and|&) checksums|Release notes)$/.test(a.textContent)));
  if(meta){
   const release=Array.from(meta.querySelectorAll("a")).find(a=>/^(Release (and|&) checksums|Release notes)$/.test(a.textContent));
   if(release){setText(release,"Release notes");release.title="Release notes and checksums";if(tag===publishedTag&&release.href===releasePrefix+priorTag)release.href=releasePrefix+publishedTag}
   meta.title="Android preview · Not on Google Play";
   const size=tag===publishedTag?(publishedBytes/1e6).toFixed(1)+" MB":meta.textContent.match(/\b\d+(?:\.\d+)?\s*MB\b/i)?.[0];
   const version=tag.split("-rn-preview.")[0],label=version+" preview"+(size?" · "+size:"")+" · ";
   const prefix=Array.from(meta.childNodes).find(n=>n.nodeType===Node.TEXT_NODE);
   if(prefix&&prefix.nodeValue!==label)prefix.nodeValue=label;
  }
  const warning=rows.find(el=>el.textContent.startsWith("Test preview only.")||el.textContent==="Not on Google Play.");
  if(warning){warning.hidden=true;warning.style.display="none"}
  const safety=rows.find(el=>el.textContent.startsWith("Back up your saved programs first.")||el.textContent.startsWith("Back up your programs before updating.")||el.textContent.startsWith("Back up first."));
  if(safety){setText(safety,"Back up first. Update without uninstalling.");safety.title="Do not uninstall the current React Native app. Flutter can stay installed separately. No automatic sync."}
  // Keep both existing fallback anchors in their original row; add the now-previous verified release.
  const older=Array.from(section.querySelectorAll("a")).find(a=>a.href===releasePrefix+"v0.2.0-rn-preview.1");
  if(older&&!Array.from(older.parentElement.querySelectorAll("a")).some(a=>a.href===releasePrefix+priorTag)){
   const previous=document.createElement("a");previous.href=releasePrefix+priorTag;previous.textContent="Previous v0.2.4";older.before(previous,document.createTextNode(" · "));
  }
  // Keep original links/spacing; only shorten wording.
  for(const a of section.querySelectorAll("a")){
   if(a.textContent==="Previous React Native preview")setText(a,"Older React Native");
   if(a.textContent==="Previous Flutter preview")setText(a,"Older Flutter");
  }
 }
 function render(){
  const active=currentLink();if(!active)return;
  restoreOriginal(active);
  let row=active.section.querySelector("[data-apk-download-count]");
  if(!row){
   row=document.createElement("div");row.dataset.apkDownloadCount="true";
   row.setAttribute("role","status");row.setAttribute("aria-live","polite");row.title="GitHub total APK downloads include repeats, not unique installers.";
   row.style.cssText="margin:6px 0 2px;line-height:1.4;overflow-wrap:anywhere;font-size:inherit";
   const main=document.createElement("strong"),note=document.createElement("div");
   main.className="apk-download-count-value";note.className="apk-download-count-note";
   note.style.cssText="font-size:0.92em;line-height:1.35";
   row.append(main,note);active.link.after(row);
  }
  const entry=result?.counts?.find(x=>x?.tag===active.tag&&Number.isSafeInteger(x.downloads)&&x.downloads>=0);
  const value=!result?"Checking downloads…":entry?(new Intl.NumberFormat().format(entry.downloads)+(entry.downloads===1?" download":" downloads")+(result.status==="stale"?" (last known)":"")):"Downloads unavailable";
  const note="Includes repeats."
  const one=row.querySelector(".apk-download-count-value"),two=row.querySelector(".apk-download-count-note");
  if(one.textContent!==value)one.textContent=value;
  if(two.textContent!==note)two.textContent=note;
  if(!requested){
   requested=true;
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),10000);
   fetch("/api/apk-download-count",{credentials:"omit",signal:controller.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{
    result=data&&["ok","stale","unavailable"].includes(data.status)&&Array.isArray(data.counts)?data:{status:"unavailable",counts:[]};render();
   }).catch(()=>{result={status:"unavailable",counts:[]};render()}).finally(()=>clearTimeout(timer));
  }
 }
 const start=()=>{const observer=new MutationObserver(render);observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:["href"]});render()};
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
