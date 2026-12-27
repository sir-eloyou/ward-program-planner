(()=>{
 "use strict";
 const repoPath="/sir-eloyou/ward-program-planner/releases/download/";
 const tagPattern=/^v\d{1,3}\.\d{1,3}\.\d{1,3}-rn-preview\.\d{1,3}$/;
 const assetName="Ward-Planner-React-Native.apk";
 let result=null, requested=false;
 function currentLink(){
  const section=document.getElementById("android-download");
  const link=section?.querySelector("a.apk-download");
  if(!link)return null;
  let u;try{u=new URL(link.href)}catch{return null}
  if(u.origin!=="https://github.com"||!u.pathname.startsWith(repoPath)||u.search||u.hash)return null;
  const pieces=u.pathname.slice(repoPath.length).split("/");
  if(pieces.length!==2||!tagPattern.test(pieces[0])||pieces[1]!==assetName)return null;
  return {section,link,tag:pieces[0]};
 }
 function text(el,value){if(el.textContent!==value)el.textContent=value}
 function simplify(active){
  const {section,link,tag}=active;
  text(link,"Download Android app");
  const rows=Array.from(section.children).filter(el=>el.tagName==="DIV"&&!el.hasAttribute("data-apk-download-count"));
  const meta=rows.find(el=>Array.from(el.querySelectorAll("a")).some(a=>/Release (and|&) checksums/.test(a.textContent)));
  if(meta){
   const release=Array.from(meta.querySelectorAll("a")).find(a=>/Release (and|&) checksums/.test(a.textContent));
   const size=meta.textContent.match(/\b\d+(?:\.\d+)?\s*MB\b/i)?.[0];
   const version=tag.split("-rn-preview.")[0];
   const label=version+" preview"+(size?" • "+size:"")+" • ";
   const prefix=Array.from(meta.childNodes).find(n=>n.nodeType===Node.TEXT_NODE);
   if(prefix&&prefix.nodeValue!==label)prefix.nodeValue=label;
   if(release)text(release,"Release & checksums");
  }
  const warning=rows.find(el=>el.textContent.startsWith("Test preview only."));
  if(warning&&!warning.hidden){warning.hidden=true;warning.style.display="none"}
  const safety=rows.find(el=>el.textContent.startsWith("Back up your saved programs first.")||el.textContent.startsWith("Back up your programs before updating."));
  if(safety){
   text(safety,"Back up your programs before updating. Install over your current React Native app.");
   safety.title="Do not uninstall the current React Native app. Flutter can stay installed separately. No automatic sync.";
  }
  const old=rows.find(el=>Array.from(el.querySelectorAll("a")).some(a=>a.textContent==="Previous React Native preview")&&Array.from(el.querySelectorAll("a")).some(a=>a.textContent==="Previous Flutter preview"));
  if(old){
   let details=section.querySelector("details[data-previous-apk-versions]");
   if(!details){
    details=document.createElement("details");details.dataset.previousApkVersions="true";
    details.style.cssText="margin:6px 0 0;text-align:center";
    const summary=document.createElement("summary");summary.textContent="Previous versions";summary.style.cssText="cursor:pointer;list-style-position:inside;min-height:36px;display:list-item";
    details.append(summary);
    for(const a of old.querySelectorAll("a")){
     const item=document.createElement("div"),copy=a.cloneNode(true);
     copy.textContent=a.textContent.includes("Flutter")?"Flutter preview":"React Native preview";
     item.append(copy);details.append(item);
    }
    old.after(details);
   }
   if(!old.hidden){old.hidden=true;old.style.display="none"}
  }
  return meta||link;
 }
 function render(){
  const active=currentLink();if(!active)return;
  const after=simplify(active);
  let row=active.section.querySelector("[data-apk-download-count]");
  if(!row){
   row=document.createElement("div");row.dataset.apkDownloadCount="true";
   row.setAttribute("role","status");row.setAttribute("aria-live","polite");
   row.style.cssText="margin:4px 0;line-height:1.4;overflow-wrap:anywhere;font-size:inherit";
   const main=document.createElement("span"),note=document.createElement("span");
   main.style.cssText="font-weight:700";
   main.className="apk-download-count-value";note.className="apk-download-count-note";
   note.style.cssText="font-size:0.92em;line-height:1.35";
   row.title="GitHub total APK downloads include repeats, not unique installers.";
   row.append(main,note);after.after(row);
  }
  const entry=result?.counts?.find(x=>x?.tag===active.tag&&Number.isSafeInteger(x.downloads)&&x.downloads>=0);
  const value=!result?"Checking downloads…":entry?(new Intl.NumberFormat().format(entry.downloads)+(entry.downloads===1?" download":" downloads")+(result.status==="stale"?" (last known)":"")):"Downloads unavailable";
  const note=" · Includes repeats."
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
