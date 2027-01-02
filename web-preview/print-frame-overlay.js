// Print-only vector frames. Keep the selected on-screen handout unchanged.
(()=>{
 "use strict";
 const ns="http://www.w3.org/2000/svg";
 const id="ward-print-vector-frames";
 function svg(accent){
  const el=document.createElementNS(ns,"svg");
  el.setAttribute("viewBox","0 0 100 100");el.setAttribute("preserveAspectRatio","none");
  el.setAttribute("aria-hidden","true");
  function rect(inset,color,width){
   const r=document.createElementNS(ns,"rect");
   for(const [key,value] of Object.entries({x:inset,y:inset,width:100-2*inset,height:100-2*inset,fill:"none",stroke:color,"stroke-width":width,"vector-effect":"non-scaling-stroke"}))r.setAttribute(key,String(value));
   el.append(r);
  }
  rect(1,"#294e63","1.8");
  if(accent)rect(2.4,"#a37b36",".9");
  return el;
 }
 function clear(){document.getElementById(id)?.remove();document.getElementById("ward-print-half-copies")?.remove()}
 function prepare(){
  clear();
  const articles=[...document.querySelectorAll("article:has(.folio)")].filter(el=>el.getClientRects().length&&!el.closest("dialog:not([open])"));
  if(!articles.length)return;
  const article=articles[0],folio=article.querySelector(".folio");
  const half=article.classList.contains("half");
  const accent=![1,6,8].some(n=>folio.classList.contains("frame-"+n));
  const layer=document.createElement("div");layer.id=id;layer.setAttribute("aria-hidden","true");
  if(half){
   layer.dataset.half="true";
   // The screen preview is a single half sheet. Print two matching copies,
   // each inside its own frame, without mutating the React-owned document.
   const copies=document.createElement("div");copies.id="ward-print-half-copies";
   for(let i=0;i<2;i++){
    const copy=article.cloneNode(true);copy.classList.remove("half");copy.removeAttribute("id");
    for(const child of copy.querySelectorAll("[id]"))child.removeAttribute("id");
    copies.append(copy);
   }
   document.body.append(copies);
  }
  layer.append(svg(accent));if(half)layer.append(svg(accent));
  document.body.append(layer);
 }
 window.addEventListener("beforeprint",prepare);
 window.addEventListener("afterprint",clear);
})();
