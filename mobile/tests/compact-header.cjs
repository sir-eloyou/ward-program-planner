const assert=require("node:assert/strict"),fs=require("node:fs");
const {SCREEN:s,PRINT:p,compactHeaderCss,previewHeaderPlan}=require("../paper-header-metrics.cjs");
const design=require("../design");
assert.equal(s.symbolScale,.8);
assert.ok(s.middle/26>=.75&&s.middle/26<=.85);
assert.ok(s.unit/25>=.75&&s.unit/25<=.85);assert.ok(s.title/21>=.75&&s.title/21<=.85);
assert.ok(s.metadata>=12&&s.notice>=11&&s.headerGap<8);
assert.ok(p.outerPt>=9&&p.metadataPt>=9&&p.middleSmallPt>=12);assert.equal(p.symbolPx,42);
assert.ok(p.middlePt/20>=.75&&p.middlePt/20<=.85);assert.ok(p.unitPt<19&&p.titlePt<16&&p.titleFirstPt<22);
const css=compactHeaderCss(),scope="header.paper-head:not(.paper-head-0)";
for(const rule of css.split("}").filter(Boolean))for(const selector of rule.split("{")[0].split(","))assert.ok(selector.includes(scope),"Unscoped Original-impacting CSS: "+selector);
assert.ok(!css.includes("font-family:")&&!css.includes(".paper-body")&&!css.includes(".paper-two")&&!css.includes("width:100%"));
assert.equal(design.headers.length,6);assert.equal(design.typographyOptions.length,6);
for(let i=0;i<3;i++){assert.equal(design.churchLines(i).length,3);assert.equal(design.churchLines(i).join(" ").toLowerCase(),design.churchName.toLowerCase())}
for(let h=0;h<6;h++)for(let t=0;t<6;t++){const v=design.styleOf({paperStyle:{header:h,typography:t,frame:7,mark:1,columns:2}});assert.equal(v.header,h);assert.equal(v.typography,t);assert.equal(v.frame,7);assert.equal(v.mark,1);assert.equal(v.columns,2)}
const source=fs.readFileSync(require("node:path").join(__dirname,"../index.js"),"utf8");
const header=source.slice(source.indexOf("function ProgramPaperHeader("),source.indexOf("function PaperColumns("));
assert.match(header,/const hm=headerMetrics/);assert.match(header,/churchLines\(typography\)\.map/);assert.match(header,/compact\?hm\.unitCompact:hm\.unit/);assert.match(header,/big\?hm\.titleFirst:modern\?hm\.titleModern:hm\.title/);assert.match(header,/previewHeaderPlan\(header,\{half,width:/);assert.match(header,/headerScale=\{scale\}/);assert.match(header,/ward-paper-header-split/);assert.match(header,/ward-paper-header-first/);
assert.match(source,/function SymbolMark\(\{ program, compactHeader=false, headerScale=1 \}\)/);
assert.match(source,/style\.header\?<ProgramPaperHeader/);assert.match(source,/compactHeaderCss\(\)\+PaperTypefaces\.printExtraCss\+"<\/style>/);
for(const width of [248,320,390,660,1024])for(const half of [false,true]){
 assert.equal(previewHeaderPlan(1,{width,half}).layout,"classic");
 assert.equal(previewHeaderPlan(2,{width,half}).layout,"modern-horizontal");
 assert.equal(previewHeaderPlan(3,{width,half}).layout,"editorial");
 assert.equal(previewHeaderPlan(4,{width,half}).layout,half?"compact-half":"compact-split");
 assert.equal(previewHeaderPlan(5,{width,half}).layout,half?"first-half":"first-split");
 const plan=previewHeaderPlan(4,{width,half});assert(plan.whole>=.8&&plan.whole<=1&&plan.side>=.6&&plan.side<=1&&plan.split>=.4&&plan.split<=1);
}
console.log("PASS approved compact metrics: all five modern headers, six typefaces, full Church title, print ≥9pt, Original/body/frames/columns unaffected");
