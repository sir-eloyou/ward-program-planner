const assert=require("node:assert/strict"),{printFrames,printFrameCss}=require("./print-frame.cjs");
for(let frame=0;frame<12;frame++)for(const half of [false,true]){
 const html=printFrames(frame,half);
 assert.equal((html.match(/class="ward-print-frame"/g)||[]).length,half?2:1);
 assert(html.includes('stroke="#294e63"')&&html.includes('vector-effect="non-scaling-stroke"'));
 assert.equal(html.includes('stroke="#a37b36"'),![1,6,8].includes(frame));
}
assert(printFrameCss.includes("@media print")&&printFrameCss.includes("position:fixed"));
console.log("PASS print-only SVG strokes for all 12 frames, full and half pages");
