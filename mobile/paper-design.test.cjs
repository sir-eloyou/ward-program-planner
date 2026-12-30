const assert=require('node:assert/strict'),p=require('./design'),share=require('./share-link');
const legacyFrames=['Original leaves','Classic single','Classic double','Corner diamonds','Olive branch','Ornamental','Minimal'];
const legacyMarks=['Original symbol','Open book','Olive sprig','Morning light','Lily','North star','No symbol'];
assert.deepEqual(p.frames.slice(0,7),legacyFrames);assert.deepEqual(p.marks.slice(0,7),legacyMarks);
for(let i=0;i<7;i++)assert.deepEqual(p.styleOf({paperStyle:{frame:i,mark:i}}),{frame:i,mark:i,header:0,columns:1,typography:0});
for(let i=7;i<12;i++){assert.equal(p.styleOf({paperStyle:{frame:i,mark:i}}).frame,i);assert(p.logos[i]);}
for(const art of [...p.corners,...p.logos].filter(Boolean))for(const shape of art.match(/<(?:path|circle|ellipse|line|rect|polyline|polygon)\b[^>]*>/g)||[]){assert(/\bfill="/.test(shape),"explicit native fill");assert(/\bstroke="/.test(shape),"explicit native stroke");}
assert.deepEqual(p.newPaperStyle(),{frame:7,mark:1,header:1,columns:0,typography:0});assert.deepEqual(p.styleOf({paperStyle:{frame:-1,mark:12,header:99,columns:88,typography:99}}),{frame:0,mark:0,header:0,columns:1,typography:0});
for(const len of [1,3,13,60]){const rows=Array.from({length:len},(_,i)=>'row'+i);assert.deepEqual(p.splitRows(rows).flat(),rows)}
const longs=["first", "b".repeat(500), "third","fourth"];assert.deepEqual(p.splitRows(longs).flat(),longs);
assert(p.useTwoColumns(p.newPaperStyle(),Array(13).fill('example')));assert(!p.useTwoColumns(p.newPaperStyle(),['short']));assert(!p.useTwoColumns({columns:2},Array(15).fill('x'),{half:true}));assert(!p.useTwoColumns({columns:2},Array(15).fill('x'),{script:true}));
const doc={l:0,title:"Synthetic title",meta:"Sample Ward · Example Stake · Jan 3",script:false,rows:[["Opening hymn","#2 · The Spirit of God"]],paperStyle:p.newPaperStyle(),paperInfo:{ward:"Sample Ward",stake:"Example Stake",details:"Jan 3",privateNotes:"PRIVATE"} ,notes:"PRIVATE"};
const result=share.publicDocument(doc);
assert.deepEqual(result.paperInfo,{ward:"Sample Ward",stake:"Example Stake",details:"Jan 3"});assert(!JSON.stringify(result).includes("PRIVATE"));
assert.equal(share.publicDocument({...doc,paperInfo:{ward:42,stake:"",details:""}}).paperInfo,undefined);
assert.deepEqual(share.publicDocument({...doc,paperStyle:{frame:2,mark:1},paperInfo:undefined}).paperStyle,{frame:2,mark:1,header:0,columns:1,typography:0});
assert.deepEqual(p.headers,["Original layout","Reverent Classic","Modern Ward","Quiet Editorial","Compact Program","Program First"]);
assert.deepEqual(p.typographyOptions,["Classic Serif","Modern Sans","Editorial","Elegant Garamond","Classic Baskerville","Geometric Montserrat"]);
for(let header=1;header<6;header++)for(let typography=0;typography<6;typography++){const style={...p.newPaperStyle(),header,typography};assert.deepEqual(p.styleOf({paperStyle:style}),style);assert.deepEqual(share.publicDocument({...doc,paperStyle:style}).paperStyle,style);}
assert.equal(p.churchLines(0).join(" ").toLowerCase(),p.churchName.toLowerCase());assert.equal(p.churchLines(2).join(" "),p.churchName);
console.log("PASS 7 legacy IDs preserved / 5 additions / bounded shared style / private fields omitted / ordered auto and two-column rules");
