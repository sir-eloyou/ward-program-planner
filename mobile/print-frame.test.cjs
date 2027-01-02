const assert=require("node:assert/strict"),{printFrames,printFrameCss}=require("./print-frame.cjs"),{corners}=require("./design");
const signatures=new Set();
for(let frame=0;frame<12;frame++)for(const half of [false,true]){
 const html=printFrames(frame,half);
 assert.equal((html.match(/class="ward-print-frame frame-/g)||[]).length,half?2:1);
 assert(html.includes("ward-print-outline"));
 const cornerCount=(html.match(/class="ward-print-corner corner-/g)||[]).length;
 assert.equal(cornerCount,([0,3,4,5,7,8,11].includes(frame)?4:0)*(half?2:1));
 assert.equal(html.includes("ward-print-strip strip-"),frame===9||frame===10);
 assert.equal(html.includes('d="M1 1H99 M1 99H99"'),frame===6||frame===9);
 assert.equal(html.includes('stroke-width="0.9"'),![1,6,8,9,10].includes(frame));
 if(!half)signatures.add(html.replace(/frame-\d+/g,"frame-X"));
}
assert.equal(signatures.size,12,"each selected frame has a distinct print design");
assert(printFrameCss.includes("@media print")&&printFrameCss.includes("position:fixed"));
console.log("PASS all 12 distinct print designs, full and half page");
