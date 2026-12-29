(()=>{"use strict";
 // Read only the application's existing verified, versioned official release footer.
 // This is the single publication source used by the existing APK counter script.
 const releaseRoot="https://github.com/sir-eloyou/ward-program-planner/releases/";
 const versionPattern=/^v\d{1,3}\.\d{1,3}\.\d{1,3}$/;
 const tagPattern=/^(v\d{1,3}\.\d{1,3}\.\d{1,3})-rn-preview\.\d{1,3}$/;
 const dismissKey="ward-android-release-banner-dismissed-v1";
 let dismissed="";try{dismissed=localStorage.getItem(dismissKey)||""}catch{}
 let banner=null,activeTag="",expanded=false,scheduled=false,renderedLang="",renderedOnline=null;
 function currentRelease(){
   const footer=document.querySelector("#root footer #android-download"),primary=footer?.querySelector("a.apk-download");
   if(!primary)return null;
   let href;try{href=new URL(primary.href)}catch{return null}
   if(href.origin!=="https://github.com"||href.search||href.hash||href.username||href.password)return null;
   const rootPath="/sir-eloyou/ward-program-planner/releases/download/";
   if(!href.pathname.startsWith(rootPath))return null;
   const [tag,name,...extra]=href.pathname.slice(rootPath.length).split("/"),match=tagPattern.exec(tag||"");
   if(extra.length||!match||!versionPattern.test(match[1])||name!=="Ward-Planner-"+match[1]+".apk")return null;
   // The old React footer initially has a generic stale APK URL; the existing
   // counter will convert it to a versioned verified release alias and notes.
   // Do not display anything until BOTH canonical link and version metadata agree.
   const version=match[1],notesUrl=releaseRoot+"tag/"+tag;
   const notes=Array.from(footer.querySelectorAll("a")).find(a=>a.href===notesUrl&&a.textContent.trim()==="Release notes");
   if(!notes?.parentElement)return null;
   const label=notes.parentElement.textContent.trim();
   if(!label.startsWith(version+" preview · "))return null;
   const size=label.match(/^v\d{1,3}\.\d{1,3}\.\d{1,3} preview · (\d{1,4}(?:\.\d)? MB) · Release notes$/)?.[1];
   if(!size)return null;
   return {tag,version,size,url:href.href,notesUrl};
 }
 const words={
  en:{badge:"ANDROID RELEASE",fix:"Android 10 updater fix",fixed:"Fixes APK verification on Android 10.",latest:"Latest Android release",changes:"See the official release notes for fixes and changes.",already:v=>"Already on "+v+"? No need to reinstall.",download:"Download APK",guide:"Update guide",hide:v=>"Dismiss release notice for "+v,offline:"Offline · Last known release",problem:"If the updater says “APK could not be verified”",intro:"Update once through your browser instead:",steps:["Open the official APK link in Chrome.","Open the APK from Downloads.","Tap Update in the Android installer."],safe:"Do not uninstall. Your saved programs and members stay with an in-place update.",stop:"If the Android system reports an invalid file, stop. Do not bypass security checks.",backup:"Back up first and check Installed version in Settings after updating.",notes:"Official release notes and checksums"},
  tl:{badge:"BERSYON NG ANDROID",fix:"Ayos sa updater ng Android 10",fixed:"Inayos ang pag-verify ng APK sa Android 10.",latest:"Pinakabagong bersyon ng Android",changes:"Tingnan ang opisyal na release notes para sa mga pagbabago at pag-aayos.",already:v=>"Nasa "+v+" na? Hindi kailangang mag-install muli.",download:"I-download ang APK",guide:"Gabay sa pag-update",hide:v=>"Itago ang abiso para sa "+v,offline:"Offline · Huling beripikadong bersyon",problem:"Kung lumalabas ang “APK could not be verified”",intro:"Mag-update nang isang beses gamit ang browser:",steps:["Buksan ang opisyal na APK link sa Chrome.","Buksan ang APK mula sa Downloads.","I-tap ang Update sa Android installer."],safe:"Huwag i-uninstall. Mananatili ang mga naka-save na programa at miyembro sa in-place update.",stop:"Kung invalid ang file ayon sa Android, huminto. Huwag lampasan ang security checks.",backup:"Mag-backup muna at tingnan ang Installed version sa Settings pagkatapos mag-update.",notes:"Opisyal na release notes at checksums"},
  ceb:{badge:"ANDROID RELEASE",fix:"Pag-ayo sa updater sa Android 10",fixed:"Giayo ang APK verification sa Android 10.",latest:"Pinakabag-ong Android release",changes:"Tan-awa ang opisyal nga release notes alang sa mga kausaban ug pag-ayo.",already:v=>"Naa na sa "+v+"? Dili kinahanglan mag-install pag-usab.",download:"I-download ang APK",guide:"Giya sa pag-update",hide:v=>"Tagoa ang pahibalo alang sa "+v,offline:"Offline · Katapusang nasusi nga release",problem:"Kung mogawas ang “APK could not be verified”",intro:"Pag-update kausa pinaagi sa browser:",steps:["Ablihi ang opisyal nga APK link sa Chrome.","Ablihi ang APK gikan sa Downloads.","I-tap ang Update sa Android installer."],safe:"Ayaw i-uninstall. Magpabilin ang imong gitipig nga mga programa ug miyembro sa in-place update.",stop:"Kung invalid ang file sa Android, hunong. Ayaw laktawi ang security checks.",backup:"Pag-backup una ug susiha ang Installed version sa Settings human mag-update.",notes:"Opisyal nga release notes ug checksums"}
 };
 // The current site uses an English APK footer; Bikol safety copy remains
 // English until reviewed rather than inventing instructions in a draft locale.
 const wordset=()=>words[document.documentElement.lang]||words.en;
 function el(tag,cls,text){const node=document.createElement(tag);if(cls)node.className=cls;if(text!==undefined)node.textContent=text;return node}
 function glyph(kind){
   const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("fill","none");svg.setAttribute("stroke","currentColor");svg.setAttribute("stroke-width","1.8");svg.setAttribute("stroke-linecap","round");svg.setAttribute("stroke-linejoin","round");svg.setAttribute("aria-hidden","true");svg.setAttribute("focusable","false");
   const p=document.createElementNS(ns,"path"),paths={phone:"M8 2h8a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Zm2 16h4",download:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",chevron:"m6 9 6 6 6-6",cross:"m6 6 12 12M18 6 6 18"};p.setAttribute("d",paths[kind]);svg.append(p);return svg;
 }
 function remove(){if(banner){banner.remove();banner=null}activeTag="";expanded=false;renderedLang="";renderedOnline=null}
 function build(meta,hero){
   const w=wordset(),lang=document.documentElement.lang||"en",tag=meta.tag;
   const fix=meta.version==="v0.2.14";
   const section=el("section","ward-android-release-banner");section.id="ward-android-release-banner";section.setAttribute("aria-labelledby","ward-android-release-title");section.dataset.releaseTag=tag;
   const row=el("div","ward-release-row"),identity=el("div","ward-release-identity"),icon=el("div","ward-release-phone-icon");icon.append(glyph("phone"));
   const copy=el("div","ward-release-copy"),metaRow=el("div","ward-release-meta");
   const pill=el("span","ward-release-badge",w.badge),version=el("span","ward-release-version",meta.version);metaRow.append(pill,version);
   const title=el("h2","ward-release-title",fix?w.fix:w.latest);title.id="ward-android-release-title";
   const desc=el("p","ward-release-description",fix?w.fixed:w.changes);
   const already=el("p","ward-release-already",w.already(meta.version));
   const offline=el("p","ward-release-offline",w.offline);offline.hidden=navigator.onLine;
   copy.append(metaRow,title,desc,already,offline);identity.append(icon,copy);
   const actions=el("div","ward-release-actions");
   const apk=el("a","ward-release-download");apk.href=meta.url;apk.referrerPolicy="no-referrer";apk.rel="noopener noreferrer";apk.append(glyph("download"),el("span","",w.download+" · "+meta.size));
   const guide=el("button","ward-release-guide");guide.type="button";guide.setAttribute("aria-controls","ward-android-release-guide");guide.setAttribute("aria-expanded",String(expanded));guide.append(glyph("chevron"),el("span","",w.guide));actions.append(apk,guide);
   const close=el("button","ward-release-dismiss");close.type="button";close.setAttribute("aria-label",w.hide(meta.version));close.append(glyph("cross"));
   row.append(identity,actions,close);
   const panel=el("div","ward-release-guide-panel");panel.id="ward-android-release-guide";panel.hidden=!expanded;
   const heading=el("h3","ward-release-guide-heading",w.problem),intro=el("p","ward-release-guide-intro",w.intro),steps=el("ol","ward-release-steps");
   w.steps.forEach((step,i)=>{const item=el("li","ward-release-step"),num=el("span","ward-release-step-number",String(i+1));num.setAttribute("aria-hidden","true");item.append(num,el("span","",step));steps.append(item)});
   const safety=el("p","ward-release-safety",w.safe),stop=el("p","ward-release-stop",w.stop),backup=el("p","ward-release-backup",w.backup);
   const notes=el("a","ward-release-notes",w.notes);notes.href=meta.notesUrl;notes.target="_blank";notes.rel="noopener noreferrer";notes.referrerPolicy="no-referrer";
   panel.append(heading,intro,steps,safety,stop,backup,notes);
   section.append(row,panel);
   guide.addEventListener("click",()=>{expanded=!expanded;guide.setAttribute("aria-expanded",String(expanded));panel.hidden=!expanded});
   close.addEventListener("click",()=>{dismissed=tag;try{localStorage.setItem(dismissKey,tag)}catch{};remove();hero.querySelector("button")?.focus({preventScroll:true})});
   hero.before(section);banner=section;activeTag=tag;renderedLang=lang;renderedOnline=navigator.onLine;
 }
 function render(){
   scheduled=false;
   const hero=document.querySelector("#root main.wrap > .hero");
   if(!hero||!hero.isConnected){remove();return}
   const meta=currentRelease();
   if(!meta||dismissed===meta.tag){remove();return}
   const lang=document.documentElement.lang||"en";
   if(!banner||!banner.isConnected||activeTag!==meta.tag||renderedLang!==lang){
     const stayExpanded=activeTag===meta.tag&&expanded;remove();expanded=stayExpanded;build(meta,hero);return;
   }
   if(banner.nextElementSibling!==hero)hero.before(banner);
   if(renderedOnline!==navigator.onLine){banner.querySelector(".ward-release-offline").hidden=navigator.onLine;renderedOnline=navigator.onLine}
 }
 function schedule(){if(scheduled)return;scheduled=true;queueMicrotask(render)}
 function start(){new MutationObserver(schedule).observe(document.getElementById("root"),{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:["href"]});new MutationObserver(schedule).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});render()}
 addEventListener("online",schedule);addEventListener("offline",schedule);
 addEventListener("storage",event=>{if(event.key===dismissKey){dismissed=event.newValue||"";schedule()}});
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
