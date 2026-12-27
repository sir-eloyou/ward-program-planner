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
 function render(){
  const active=currentLink();if(!active)return;
  let row=active.section.querySelector("[data-apk-download-count]");
  if(!row){
   row=document.createElement("div");row.dataset.apkDownloadCount="true";
   row.setAttribute("role","status");row.setAttribute("aria-live","polite");
   row.style.cssText="margin:6px 0 2px;line-height:1.4;overflow-wrap:anywhere;font-size:inherit";
   const main=document.createElement("strong"),note=document.createElement("div");
   main.className="apk-download-count-value";note.className="apk-download-count-note";
   note.style.cssText="font-size:0.92em;line-height:1.35";
   row.append(main,note);active.link.after(row);
  }
  const entry=result?.counts?.find(x=>x?.tag===active.tag&&Number.isSafeInteger(x.downloads)&&x.downloads>=0);
  const value=!result?"Total APK downloads: checking…":entry?("Total APK downloads: "+new Intl.NumberFormat().format(entry.downloads)+(result.status==="stale"?" (last known)":"")):"Total APK downloads: unavailable";
  const note=active.tag+" · GitHub counts repeats, not unique installers.";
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
