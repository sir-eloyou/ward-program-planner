// Presentation-only metrics for the five modern header layouts. Legacy header
// 0, body text, frames, columns and all typography selections are unchanged.
const SCREEN=Object.freeze({
 symbolScale:.8,outer:11,outerSmall:10.5,middle:21,middleSmall:17,
 outerLine:16,outerSmallLine:15,middleLine:28,middleSmallLine:23,
 unit:20,unitCompact:18,title:17,titleModern:19,titleFirst:22,
 metadata:12,notice:11,headerGap:6,smallGap:2,identityGap:4,sideGap:9,
 ruleGap:3,splitGap:10,splitInset:9,firstGap:10,lastRuleGap:4
});
const PRINT=Object.freeze({
 symbolPx:42,outerPt:9.25,middlePt:16,middleSmallPt:12.5,
 unitPt:16,titlePt:14,titleFirstPt:18.5,metadataPt:9.5,
 headerBottomPx:8,headerGapPx:8,sideGapPx:10,splitGapPx:9,
 splitInsetPx:8,headingMarginPx:6,editorialMarkMarginPx:6
});
const scope="header.paper-head:not(.paper-head-0)";
function compactHeaderCss(){
 const p=PRINT;
 // The specificity and explicit modern-only scope keep Original unchanged.
 // No body sizing, width, frame geometry, column arrangement or font-family
 // declaration is modified. Printed metadata remains above 9pt.
 return [
 scope+"{padding-bottom:"+p.headerBottomPx+"px;margin-bottom:"+p.headerGapPx+"px}",
 scope+" svg,"+scope+" img{width:"+p.symbolPx+"px;height:"+p.symbolPx+"px}",
 scope+" .paper-head-horizontal{gap:"+p.sideGapPx+"px}",
 scope+" hr{margin-block:5px}",
 scope+" .paper-church-line{font-size:"+p.outerPt+"pt;line-height:1.31}",
 scope+" .paper-church-line.line-2{font-size:"+p.middlePt+"pt;line-height:1.25}",
 scope+".paper-head-4 .paper-church-line.line-2,"+scope+".paper-head-5 .paper-church-line.line-2{font-size:"+p.middleSmallPt+"pt}",
 scope+" .paper-unit{font-size:"+p.unitPt+"pt;line-height:1.3}",
 scope+" .paper-stake,"+scope+" .paper-meta{font-size:"+p.metadataPt+"pt;line-height:1.4}",
 scope+" .paper-title{font-size:"+p.titlePt+"pt;margin:"+p.headingMarginPx+"px 0}",
 scope+".paper-head-5 .paper-title{font-size:"+p.titleFirstPt+"pt}",
 scope+" .paper-head-split,"+scope+" .paper-head-first{gap:"+p.splitGapPx+"px}",
 scope+" .paper-head-split>.paper-meta-block{padding-left:"+p.splitInsetPx+"px}",
 "body.paper-half "+scope+" .paper-head-split>.paper-meta-block{padding-left:0}",
 scope+".paper-head-3 svg,"+scope+".paper-head-3 img{margin:"+p.editorialMarkMarginPx+"px auto}"
 ].join("");
}
// Layout semantics follow the chosen physical paper format, not the phone/tablet
// viewport. Scale only the header within its measured paper content width.
// A full-page split remains a split on a phone; half-page uses the same compact
// stacked structure as the print stylesheet. The body/Original are untouched.
function previewHeaderPlan(header,{half=false,width=0}={}){
 const w=Number.isFinite(width)&&width>0?width:326;
 const clamp=(v,min)=>Math.min(1,Math.max(min,v));
 const whole=clamp(w/300,.8),side=clamp(w/340,.60),split=clamp(w/430,.40);
 const layout=header===2?"modern-horizontal":header===3?"editorial":header===4?(half?"compact-half":"compact-split"):header===5?(half?"first-half":"first-split"):"classic";
 return {layout,whole,side,split};
}
module.exports={SCREEN,PRINT,compactHeaderCss,previewHeaderPlan};
