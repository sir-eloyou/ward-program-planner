"use strict";
// Print-only vector artwork. Match the selected Paper preview, not a generic
// rectangle. Keep strokes independent of background-print settings.
const {corners}=require("./design");
const original =
  '<svg xmlns="http://www.w3.org/2000/svg" width="82" height="82"><path d="M2 2Q18 16 71 9" fill="none" stroke="#ac8040" stroke-width="1.3"/>\n<path fill="#af8542" d="M12 7Q17 0 27 4Q22 10 12 7M23 10Q30 10 36 19Q25 18 23 10M32 11Q37 2 49 3Q44 11 32 11M45 11Q55 10 61 17Q50 18 45 11M57 10Q66 1 78 5Q69 12 57 10"/>\n<circle cx="18" cy="14" r="2.2" fill="#284c61"/><g transform="matrix(0 1 1 0 0 0)"><path d="M2 2Q18 16 71 9" fill="none" stroke="#ac8040" stroke-width="1.3"/>\n<path fill="#af8542" d="M12 7Q17 0 27 4Q22 10 12 7M23 10Q30 10 36 19Q25 18 23 10M32 11Q37 2 49 3Q44 11 32 11M45 11Q55 10 61 17Q50 18 45 11M57 10Q66 1 78 5Q69 12 57 10"/>\n<circle cx="18" cy="14" r="2.2" fill="#284c61"/></g><path fill="#bd944c" d="M12 12l10 6-4 4z"/></svg>';
const ink="#294e63", gold="#a37b36";
const wave="M0 3Q25 0 50 3T100 3T150 3T200 3T250 3T300 3T350 3T400 3M0 9Q25 6 50 9T100 9T150 9T200 9T250 9T300 9T350 9T400 9";
// Android's print WebView can resolve percentage heights against the content
// rather than the printed sheet. Use a single, physical-size SVG per sheet
// panel so the corner art and the border always share the same coordinates.
function paperGeometry(size="A4",half=false) {
 const [w,h]=size==="Letter"?[215.9,279.4]:[210,297];
 const pageWidth=(half?h:w)-20, pageHeight=(half?w:h)-20;
 const width=pageWidth-4, height=pageHeight-4, gap=half?width*.03:0;
 return {width,height,gap,panelWidth:half?(width-gap)/2:width};
}
function cornerSvg(frame) {
 const raw=frame===0?original:corners[frame];
 if(!raw)return "";
 let svg=raw.replace(/^<svg\b([^>]*)>/,(_,attrs)=>{
  const hasViewBox=/\bviewBox=/.test(attrs);
  attrs=attrs.replace(/\s(?:width|height|x|y)="[^"]*"/g,"");
  return '<svg'+attrs+' x="0" y="0" width="10" height="10"'+
    (hasViewBox?'':' viewBox="0 0 82 82"')+'>';
 });
 return svg;
}
function panelSvg(frame,w,h) {
 const rect=(i,color,stroke)=>'<rect x="'+i+'" y="'+i+'" width="'+(w-2*i)+'" height="'+(h-2*i)+'" fill="none" stroke="'+color+'" stroke-width="'+stroke+'"/>';
 let art=rect(1.8,frame===6?gold:ink,.45);
 if(![1,6,8,9,10].includes(frame))art+=rect(3.5,gold,.23);
 const corner=cornerSvg(frame), d=2;
 if(corner) {
  for(const [x,y,sx,sy] of [[d,d,1,1],[w-d,d,-1,1],[d,h-d,1,-1],[w-d,h-d,-1,-1]])
   art+='<g transform="translate('+x+' '+y+') scale('+sx+' '+sy+')">'+corner+'</g>';
 }
 if(frame===9||frame===10) {
  for(const y of [2.2,h-5.5])art+='<svg x="8" y="'+y+'" width="'+(w-16)+'" height="3.3" viewBox="0 0 400 14" preserveAspectRatio="none"><path d="'+(frame===9?"M0 3H400M0 9H400":wave)+'" fill="none" stroke="'+gold+'" stroke-width="1"/></svg>';
 }
 return '<svg class="ward-print-panel" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="none" aria-hidden="true">'+art+'</svg>';
}
function printFrames(frame,half,size="A4") {
 if(!Number.isInteger(frame)||frame<0||frame>11)frame=0;
 const g=paperGeometry(size,half), panel=panelSvg(frame,g.panelWidth,g.height);
 return '<div class="ward-print-frames" aria-hidden="true" style="--frame-width:'+g.width+'mm;--frame-height:'+g.height+'mm;--frame-gap:'+g.gap+'mm">'+panel+(half?panel:"")+'</div>';
}
const printFrameCss=[
 ".ward-print-frames{display:none}",
 "@media print{",
 "body>article{border:0!important;outline:0!important}",
 "body>article>span[style*='position:absolute']{display:none!important}",
 ".ward-print-frames{position:fixed;top:2mm;left:2mm;display:flex;width:var(--frame-width);height:var(--frame-height);gap:var(--frame-gap);z-index:2147483647;pointer-events:none;overflow:hidden}",
 ".ward-print-panel{display:block;flex:1;min-width:0;width:0;height:100%;overflow:hidden}",
 "}"
].join("\n");
module.exports={printFrames,printFrameCss,paperGeometry};
