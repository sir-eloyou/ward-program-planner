const assert=require("node:assert/strict"),{printFrames,printFrameCss,paperGeometry}=require("./print-frame.cjs");
const signatures=new Set();
for(const size of ["A4","Letter"])for(const half of [false,true])for(let frame=0;frame<12;frame++){
 const html=printFrames(frame,half,size),g=paperGeometry(size,half);
 assert.equal((html.match(/class="ward-print-panel"/g)||[]).length,half?2:1);
 assert.equal((html.match(/<g transform="translate\(/g)||[]).length,([0,3,4,5,7,8,11].includes(frame)?4:0)*(half?2:1));
 assert(html.includes('viewBox="0 0 '+g.panelWidth+' '+g.height+'"'));
 assert(html.includes('--frame-height:'+g.height+'mm'));
 assert(g.height>0&&g.panelWidth>0);
 if(!half&&size==="A4")signatures.add(html);
}
assert.equal(signatures.size,12);
assert(printFrameCss.includes("position:fixed"));
assert.deepEqual(paperGeometry("A4",false),{width:186,height:273,gap:0,panelWidth:186});
console.log("PASS 12 frame designs, A4/Letter, full/half physical geometry");
