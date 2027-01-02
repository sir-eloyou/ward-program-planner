"use strict";
// Print-only vector artwork. Match the selected Paper preview, not a generic
// rectangle. Keep strokes independent of background-print settings.
const {corners}=require("./design");
const original =
  '<svg xmlns="http://www.w3.org/2000/svg" width="82" height="82"><path d="M2 2Q18 16 71 9" fill="none" stroke="#ac8040" stroke-width="1.3"/>\n<path fill="#af8542" d="M12 7Q17 0 27 4Q22 10 12 7M23 10Q30 10 36 19Q25 18 23 10M32 11Q37 2 49 3Q44 11 32 11M45 11Q55 10 61 17Q50 18 45 11M57 10Q66 1 78 5Q69 12 57 10"/>\n<circle cx="18" cy="14" r="2.2" fill="#284c61"/><g transform="matrix(0 1 1 0 0 0)"><path d="M2 2Q18 16 71 9" fill="none" stroke="#ac8040" stroke-width="1.3"/>\n<path fill="#af8542" d="M12 7Q17 0 27 4Q22 10 12 7M23 10Q30 10 36 19Q25 18 23 10M32 11Q37 2 49 3Q44 11 32 11M45 11Q55 10 61 17Q50 18 45 11M57 10Q66 1 78 5Q69 12 57 10"/>\n<circle cx="18" cy="14" r="2.2" fill="#284c61"/></g><path fill="#bd944c" d="M12 12l10 6-4 4z"/></svg>';
const ink="#294e63",gold="#a37b36";
const wave="M0 3Q25 0 50 3T100 3T150 3T200 3T250 3T300 3T350 3T400 3M0 9Q25 6 50 9T100 9T150 9T200 9T250 9T300 9T350 9T400 9";
function outline(frame) {
 const rect=(inset,color,width)=>'<rect x="'+inset+'" y="'+inset+'" width="'+(100-2*inset)+'" height="'+(100-2*inset)+'" fill="none" stroke="'+color+'" stroke-width="'+width+'" vector-effect="non-scaling-stroke"/>';
 const horizontal=color=>'<path d="M1 1H99 M1 99H99" fill="none" stroke="'+color+'" stroke-width="1.8" vector-effect="non-scaling-stroke"/>';
 const outer=frame===6?horizontal(gold):frame===9?horizontal(ink):rect(1,ink,1.8);
 const inner=![1,6,8,9,10].includes(frame)?rect(2.4,gold,.9):"";
 return '<svg class="ward-print-outline" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">'+outer+inner+'</svg>';
}
function ornaments(frame) {
 const corner=frame===0?original:corners[frame];
 const normalized=corner&&!corner.includes("viewBox")?corner.replace("<svg ",'<svg viewBox="0 0 82 82" '):corner;
 const cornersHtml=normalized?[0,1,2,3].map(i=>'<span class="ward-print-corner corner-'+i+'">'+normalized+'</span>').join(""):"";
 const strips=frame===9||frame===10?[0,1].map(i=>'<span class="ward-print-strip strip-'+i+'"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 14" preserveAspectRatio="none"><path d="'+(frame===9?"M0 3H400M0 9H400":wave)+'" fill="none" stroke="'+gold+'" stroke-width="1" vector-effect="non-scaling-stroke"/></svg></span>').join(""):"";
 return cornersHtml+strips;
}
function printFrames(frame,half) {
 if(!Number.isInteger(frame)||frame<0||frame>11)frame=0;
 const one='<div class="ward-print-frame frame-'+frame+'">'+outline(frame)+ornaments(frame)+'</div>';
 return '<div class="ward-print-frames" aria-hidden="true">'+one+(half?one:"")+'</div>';
}
const printFrameCss=`
.ward-print-frames{display:none}
@media print{
 body>article{border:0!important;outline:0!important}
 body>article>span[style*="position:absolute"]{display:none!important}
 .ward-print-frames{position:fixed;display:flex;inset:2mm;gap:3%;z-index:2147483647;pointer-events:none}
 .ward-print-frame{display:block;position:relative;flex:1;min-width:0;width:100%;height:100%;overflow:visible}
 .ward-print-outline{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
 .ward-print-corner{position:absolute;width:37px;height:37px;display:block}
 .ward-print-corner>svg{display:block;width:100%;height:100%}
 .ward-print-corner.corner-0,.ward-print-corner.corner-2{left:1.6%}
 .ward-print-corner.corner-1,.ward-print-corner.corner-3{right:1.6%}
 .ward-print-corner.corner-0,.ward-print-corner.corner-1{top:1.6%}
 .ward-print-corner.corner-2,.ward-print-corner.corner-3{bottom:1.6%}
 .ward-print-corner.corner-1{transform:scaleX(-1)}
 .ward-print-corner.corner-2{transform:scaleY(-1)}
 .ward-print-corner.corner-3{transform:scale(-1,-1)}
 .ward-print-strip{position:absolute;left:5%;width:90%;height:14px}
 .ward-print-strip.strip-0{top:1.3%}.ward-print-strip.strip-1{bottom:1.3%}
 .ward-print-strip>svg{display:block;width:100%;height:100%}
 body.paper-half .ward-print-frame{width:48.5%}
}
`;
module.exports={printFrames,printFrameCss};
