"use strict";
// SVG strokes, not CSS outlines or background images: Android print services
// may omit those. Fixed print frames repeat in the WebView's paged output.
function frameSvg(frame){
 const accent=![1,6,8].includes(frame);
 return '<svg class="ward-print-frame" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">'+
   '<rect x="1" y="1" width="98" height="98" fill="none" stroke="#294e63" stroke-width="1.8" vector-effect="non-scaling-stroke"/>'+
   (accent?'<rect x="2.4" y="2.4" width="95.2" height="95.2" fill="none" stroke="#a37b36" stroke-width="0.9" vector-effect="non-scaling-stroke"/>':'')+
   '</svg>';
}
function printFrames(frame,half){
 return '<div class="ward-print-frames" aria-hidden="true">'+frameSvg(frame)+(half?frameSvg(frame):'')+'</div>';
}
const printFrameCss=`
.ward-print-frames{display:none}
@media print{
 body>article{border:0!important;outline:0!important}
 .ward-print-frames{position:fixed;display:flex;inset:2mm;gap:3%;z-index:2147483647;pointer-events:none}
 .ward-print-frame{display:block;flex:1;min-width:0;width:100%;height:100%;overflow:visible}
 body.paper-half .ward-print-frame{width:48.5%}
}
`;
module.exports={printFrames,printFrameCss};
