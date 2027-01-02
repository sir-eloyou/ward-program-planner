// Add accessible icon-only presentation without replacing React-owned nodes.
(()=>{
 "use strict";
 const back=/^(?:back(?: to .+)?|bumalik(?: sa .+)?|balik(?: sa .+)?)$/iu;
 const close=/^(?:close|isara|sirad-i|sirado)$/iu;
 function scan(){
  for(const el of document.querySelectorAll("#root button,#root a")){
   const text=(el.textContent||"").replace(/^[\s←‹«]+|[\s→]+$/gu,"").trim();
   const kind=back.test(text)?"back":close.test(text)?"close":null;
   if(!kind){el.removeAttribute("data-ward-icon-action");continue;}
   if(!el.hasAttribute("aria-label"))el.setAttribute("aria-label",text);
   if(!el.hasAttribute("title"))el.setAttribute("title",text);
   el.setAttribute("data-ward-icon-action",kind);
  }
 }
 const start=()=>{scan();new MutationObserver(scan).observe(document.getElementById("root")||document.body,{subtree:true,childList:true,characterData:true});};
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
