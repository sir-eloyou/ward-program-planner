const fs=require('node:fs');const path=require('node:path');const crypto=require('node:crypto');
const src=process.argv[2],out=process.argv[3],dir=__dirname;
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const pins={"app.js":"73ce97693e99c63fa3261d6832152bf65050ed693de4a5c7d72fb89b2b96afa7","index.html":"c8d65b4a2b522c50f0d15595f953cb194d0b84aa14d79402ea42662eae2f81b5","sw.js":"1ea74d1154cb35ddeef14c312fa3a2da7c7d72fb89b2b96afa7"};
pins["sw.js"]="1ea74d1154cb35ddeef14c312fa3a2da7cde31b673504af77287f4df671e6a90";
for(const [name,digest] of Object.entries(pins))if(sha(fs.readFileSync(path.join(src,name)))!==digest)throw Error('Exact current live source changed: '+name);
let s=fs.readFileSync(path.join(src,"app.js"),'utf8');
function cut(start,end,replacement) {const a=s.indexOf(start),b=s.indexOf(end,a);if(a<0||b<=a)throw Error('Missing patch boundary: '+start);s=s.slice(0,a)+replacement+s.slice(b);}
cut("function ee(e,t){const explicit=Number.isInteger(e.hymnEdition)","const resolveHymnEdition=ee;",fs.readFileSync(path.join(dir,"core.js"),'utf8'));
cut("function ga({i:e,l:t,save:n,t:r})","function _a(",fs.readFileSync(path.join(dir,"hymn-ui.js"),'utf8'));
const replacements=[["D=[`English`,`Tagalog`,`Cebuano`]","D=[`English`,`Tagalog`,`Cebuano`,`Bikol (Bicolano)`]"],["function vl(e,t,n,r,i,a=!1){let","function vl(e,t,n,r,i,a=!1){if(n===3)return bikolScript(e,t,i);let"],["_.fallback&&(S=o(`Confirm the hymn edition. Using `","_.editionIndex===3&&(S=\"Bikol edition · Official hymn #\"+_.number);_.fallback&&(S=o(`Confirm the hymn edition. Using `"],["r=[`English`,`Tagalog`,`Cebuano`],i=[`en`,`tl`,`ceb`],a=(e,t)=>e?.split(`|`)[t]??e?.split(`|`)[0]??``","r=[`English`,`Tagalog`,`Cebuano`,`Bikol (Bicolano)`],i=[`en`,`tl`,`ceb`,`bik`],a=(e,t)=>t===3?bikolText(e?.split(`|`)[0]||\"\"):e?.split(`|`)[t]??e?.split(`|`)[0]??``"],["return[i||(explicit&&editionIndex!==t?edition:``),n&&`#`+n,r]","return[i||(editionIndex===3||explicit&&editionIndex!==t?edition:``),n&&`#`+n,r]"],["C(e.k)&&![...e.num,...e.text].some(Boolean)","C(e.k)&&!hasHymn(e)"],["be=R?t.print:t.read","be=Number.isInteger(I?.programLanguage)&&r[I.programLanguage]?I.programLanguage:R?t.print:t.read"],["ne(e.id),he(t.ui),ce(0)","ne(e.id),he(Number.isInteger(e.programLanguage)&&r[e.programLanguage]?e.programLanguage:t.ui),ce(0)"],["value:t[e],onChange:n=>{t[e]=+n.target.value,P()},children:r.map((e,t)=>n.jsx(`option`,{value:t,children:e},e))","value:I&&[\"edit\",\"preview\",\"live\"].includes(E)&&e!==\"ui\"&&Number.isInteger(I.programLanguage)?I.programLanguage:t[e],onChange:n=>{const value=+n.target.value;if(I&&[\"edit\",\"preview\",\"live\"].includes(E)&&e!==\"ui\"&&(Number.isInteger(I.programLanguage)||value===3))I.programLanguage=value;else t[e]=value;P()},children:(e===\"ui\"?r.slice(0,3):r).map((e,t)=>n.jsx(`option`,{value:t,children:e},e))"],["st(I,`title`,`Title|Pamagat|Titulo`)","n.jsxs(\"label\",{children:[\"Program language\",n.jsx(\"select\",{\"aria-label\":\"Program language\",value:Number.isInteger(I.programLanguage)?I.programLanguage:-1,onChange:(event)=>{const chosen=+event.target.value;if(chosen===-1){delete I.programLanguage;he(t.ui)}else{I.programLanguage=chosen;he(chosen)}P()},children:[n.jsx(\"option\",{value:-1,children:\"Use app defaults\"}),...r.map((name,index)=>n.jsx(\"option\",{value:index,children:name},name))]})]}),I.programLanguage===3&&n.jsx(\"small\",{className:\"fieldHelp\",children:\"Bikol program wording — draft, native-speaker review needed. \"+bikolDraft.strings.draftReviewNotice}),st(I,`title`,`Title|Pamagat|Titulo`)"],["initial:t.print,makeDoc","initial:Number.isInteger(nn.programLanguage)?nn.programLanguage:t.print,makeDoc"],["p:I,l:A,t:F,role:a(c[e.k],A)","p:I,l:A===3?0:A,t:F,role:a(c[e.k],A)"],["C(e.k)&&st(e.num,A,","C(e.k)&&A!==3&&st(e.num,A,"],["(C(e.k)||[1,4,7,8,13,15,16].includes(e.k))&&Ct(e)","((C(e.k)&&A!==3)||[1,4,7,8,13,15,16].includes(e.k))&&Ct(e)"],["r=!!e.script[A].trim()","r=!!e.script[A]?.trim()"],["![0,1,2].includes(o.l)","![0,1,2,3].includes(o.l)"],["[`en`,`tl`,`ceb`][e.l]","[`en`,`tl`,`ceb`,`bik`][e.l]"],["[`Conductor’s script`,`Iskrip ng nangangasiwa`,`Iskrip sa tigpahigayon`]","[`Conductor’s script`,`Iskrip ng nangangasiwa`,`Iskrip sa tigpahigayon`,`Conductor’s script (Bikol draft)`]"],["[`Handout`,`Polyeto`,`Handout`])[e.l]","[`Handout`,`Polyeto`,`Handout`,`Handout (Bikol draft)`])[e.l]"],["[`Print`,`I-print`,`I-print`][e.l]","[`Print`,`I-print`,`I-print`,`I-print`][e.l]"],["![t.ui,t.read,t.print].every(e=>r[e])","!(r.slice(0,3)[t.ui]&&[t.read,t.print].every(e=>r[e]))"],["I.place,attendanceOutput(I,be)&&","I.place,be===3&&n.jsx(\"small\",{children:\"Bikol wording draft · native-speaker review needed\"}),attendanceOutput(I,be)&&"],["attendanceOutput(n,t)].filter(Boolean)","attendanceOutput(n,t),t===3?\"Bikol wording draft · native-speaker review needed\":\"\"].filter(Boolean)"]];
for(const [old,next] of replacements){const n=s.split(old).length-1;if(n!==1)throw Error('Expected exactly one patch target: '+old.slice(0,90)+' found '+n);s=s.replace(old,()=>next);}
// The original Vite print chunks import the old main bundle for runtime
// exports. Loading that full original app from a revised main bundle can
// remount the app and discard the current share dialog. Retarget the import
// graph to this reviewed main module. New names avoid overwriting any
// existing production assets; each actual byte digest is recorded.
const revision=sha(s).slice(0,12);
const main="index-bikol-review-"+revision+".js";
const modules={"jspdf.es.min-DUIInkA2.js":"jspdf-bikol-"+revision+".js","html2canvas-Bmkslshv.js":"html2canvas-bikol-"+revision+".js","index.es-7wQpOgKt.js":"index-es-bikol-"+revision+".js","purify.es-Ce9rJHYe.js":"purify-bikol-"+revision+".js"};
const mapping={"index-3JL4o8XR.js":main,...modules};
function retarget(value){for(const [from,to] of Object.entries(mapping))value=value.split(from).join(to);return value;}
s=retarget(s);
const digest=sha(s),name="assets/"+main;
fs.mkdirSync(path.join(out,"assets"),{recursive:true});fs.writeFileSync(path.join(out,name),s);
const fileHashes={[name]:digest};
for(const [from,to] of Object.entries(modules)){
 const raw=fs.readFileSync(path.join(out,"assets",from),"utf8");
 const patched=retarget(raw);
 if(patched===raw)throw Error("Dynamic module was not retargeted: "+from);
 fs.writeFileSync(path.join(out,"assets",to),patched);
 fileHashes["assets/"+to]=sha(patched);
}
const old="assets/index-rn-download-73ce97693e99.js";
let html=fs.readFileSync(path.join(src,"index.html"),"utf8"),sw=fs.readFileSync(path.join(src,"sw.js"),"utf8");
if(!html.includes(old)||!sw.includes(old))throw Error('Previous script missing');
html=html.replace(old,name);sw=retarget(sw.replace(old,name)).replace(/ward-[a-zA-Z0-9-]+(?=["'])/,"ward-bikol-review-"+revision);
// A new cache must not precache old HTML via the browser HTTP cache.
// Request cache:reload on installation preserves fresh and returning users.
sw=sw.replace(/c\.addAll\((\[[\s\S]*?\])\)/,"c.addAll($1.map(url=>new Request(url,{cache:\"reload\"})))");
if(!sw.includes('cache:"reload"'))throw Error("Service worker precache refresh was not applied");
// Scope lookups to this installed app version and request online HTML fresh.
// Never delete IndexedDB, localStorage, or old immutable deployed assets.
const previousHandler="self.onfetch=e=>{if(e.request.method==='GET')e.respondWith(caches.match(e.request,{ignoreVary:true}).then(r=>r||fetch(e.request)))}";
if(!sw.includes(previousHandler))throw Error('Expected exact old navigation handler');
sw=sw.replace(previousHandler,"self.onfetch=e=>{\n const req=e.request;\n if(req.method!=='GET'||new URL(req.url).origin!==self.location.origin)return;\n if(req.mode==='navigate'){\n  e.respondWith((async()=>{\n   try{const online=await fetch(req,{cache:'reload'});if(online.ok)return online;}catch{}\n   const current=await caches.open(version);\n   return await current.match(req,{ignoreVary:true})||await current.match('/index.html')||await current.match('/')||new Response('Ward Planner is unavailable offline until its first online visit.',{status:503,headers:{'Content-Type':'text/plain;charset=utf-8'}});\n  })());\n  return;\n }\n e.respondWith(caches.open(version).then(current=>current.match(req,{ignoreVary:true})).then(r=>r||fetch(req)));\n}").replace("ward-bikol-review-"+revision,"ward-bikol-review-"+revision+"-nav1");
fs.writeFileSync(path.join(out,"index.html"),html);fs.writeFileSync(path.join(out,"sw.js"),sw);
fs.writeFileSync(path.join(out,"review-manifest.json"),JSON.stringify({status:"review-only",source:pins,files:{"index.html":sha(html),"sw.js":sha(sw),...fileHashes}},null,2));
console.log("Bikol review exact patch",name,digest);
