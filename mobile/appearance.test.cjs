const assert=require("node:assert/strict");
const {PALETTE:p,normalizeAppearance,resolveAppearance,mapStyle,color,contrast}=require("./appearance.cjs");
assert.equal(normalizeAppearance(undefined),"system");assert.equal(normalizeAppearance("bad"),"system");assert.equal(resolveAppearance("system","dark"),"dark");assert.equal(resolveAppearance("system","light"),"light");assert.equal(resolveAppearance("light","dark"),"light");assert.equal(resolveAppearance("dark","light"),"dark");
const original={backgroundColor:"white",borderColor:"#c5d2da",color:"#173651",padding:14};assert.equal(mapStyle(original,false,"view"),original);assert.deepEqual(mapStyle(original,true,"input"),{...original,backgroundColor:p.field,borderColor:p.controlLine,color:p.text});assert.equal(original.backgroundColor,"white");
assert.equal(mapStyle([{backgroundColor:"#f7f9fa"},state=>({backgroundColor:state.pressed?"#195176":"white"})][1],true,"pressable")({pressed:true}).backgroundColor,p.primary);
assert.equal(color("#896523"),p.warning);assert.equal(color("#215b48"),p.success);assert.equal(color("#9c2c2c"),p.danger);assert.equal(color("transparent","background"),"transparent");
for(const [fg,bg] of [[p.text,p.bg],[p.text,p.surface],[p.text,p.primary],[p.muted,p.surface],[p.link,p.surface],[p.gold,p.nav],[p.dateText,p.date],[p.warning,p.warningBg],[p.success,p.successBg],[p.danger,p.dangerBg]])assert.ok(contrast(fg,bg)>=4.5,fg+" / "+bg);
assert.ok(contrast(p.controlLine,p.field)>=3);assert.ok(contrast(p.controlLine,p.surface)>=3);
console.log("PASS native theme: Light unchanged; System follows OS; Dark semantic palette; accessible text and interactive borders; pure non-mutating styles.");
