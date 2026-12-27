const {chromium}=require("playwright"),fs=require("fs"),path=require("path"),http=require("http"),assert=require("node:assert/strict");
const root=path.resolve("pwa-qa");const out=path.join(root,"evidence");fs.mkdirSync(out,{recursive:true});
let mode="old";
const server=http.createServer((req,res)=>{
 const u=new URL(req.url,"http://localhost");
 let rel=u.pathname==="/"?"index.html":decodeURIComponent(u.pathname.slice(1));
 if(rel.includes("..")){res.writeHead(400);return res.end()}
 const f=path.join(root,mode,rel);
 if(!f.startsWith(path.join(root,mode)+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404);return res.end()}
 const suffix=path.extname(f),mime={".html":"text/html",".js":"application/javascript",".css":"text/css",".png":"image/png",".webp":"image/webp",".svg":"image/svg+xml",".woff2":"font/woff2",".ttf":"font/ttf",".webmanifest":"application/manifest+json",".txt":"text/plain"}[suffix]||"application/octet-stream";
 res.writeHead(200,{"Content-Type":mime,"Cache-Control":"no-store"});res.end(fs.readFileSync(f));
});
(async()=>{
 await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
 const url="http://127.0.0.1:"+server.address().port+"/";
 const browser=await chromium.launch({headless:true});
 const ctx=await browser.newContext({viewport:{width:390,height:844},serviceWorkers:"allow"});
 const newVersion="ward-hymn-layout-1109295ce7fa";
 const oldVersion="ward-rn-download-3ffe56383d5e";
 const click=async(p,label)=>p.getByRole("button",{name:label,exact:true}).first().click();
 let p=await ctx.newPage();
 const assertRetained=async(page)=>{await page.locator(".entry").filter({hasText:"QA PWA Retained"}).first().waitFor({state:"visible",timeout:15000});const records=await page.locator(".entry").evaluateAll(entries=>entries.map(e=>e.innerText.split(/\n/).map(x=>x.trim())));const correct=records.filter(lines=>lines.includes("QA PWA Retained")&&lines.includes("Attendance: 10"));assert.equal(correct.length,1,JSON.stringify(records));};
 try{
  await p.goto(url,{waitUntil:"domcontentloaded"});
  await click(p,"Got it");
  const downloadLinks=async page=>await page.locator("#android-download a").evaluateAll(els=>els.map(e=>e.href));
  const oldLinks=await downloadLinks(p);
  assert.ok(oldLinks.some(x=>x.includes("v0.2.0-rn-preview.1/Ward-Planner-React-Native.apk")));
  assert.ok(oldLinks.some(x=>x.includes("v0.1.1-preview.2")));
  await p.waitForFunction(async()=>!!navigator.serviceWorker.controller&&(await caches.keys()).includes("ward-rn-download-3ffe56383d5e"),{},{timeout:45000});
  await click(p,"Sacrament Meeting");
  await p.getByLabel("Title",{exact:true}).fill("QA PWA Retained");
  await p.getByLabel("Attendance (actual headcount)",{exact:false}).fill("10");
  await p.screenshot({path:path.join(out,"old-record.png")});
  await p.waitForTimeout(500);
  // Only server switches. Do not clear storage, unregister workers or reset
  // the browser context: this models a returning installed web user.
  mode="new";
  await p.evaluate(async()=>{const reg=await navigator.serviceWorker.getRegistration();await reg.update()});
  await p.waitForFunction(async()=>{const r=await navigator.serviceWorker.getRegistration();return !!r.waiting && (await caches.keys()).includes("ward-hymn-layout-1109295ce7fa")},{},{timeout:45000});
  await p.close();await new Promise(r=>setTimeout(r,1000));
  p=await ctx.newPage();await p.goto(url,{waitUntil:"domcontentloaded"});
  await click(p,"Got it");
  console.log("Returning user opened new session and acknowledged advisory");
  await p.waitForFunction(async()=>{const k=await caches.keys();return !!navigator.serviceWorker.controller&&k.includes("ward-hymn-layout-1109295ce7fa")&&!k.includes("ward-rn-download-3ffe56383d5e")},{},{timeout:45000});
  assert.deepEqual(await downloadLinks(p),oldLinks,"Website Android download or Flutter fallback changed unexpectedly");
  console.log("Exact new cache activated; old cache retired; download links unchanged");
  const scripts=await p.evaluate(()=>[...document.scripts].map(s=>s.src));
  assert.ok(scripts.some(s=>s.includes("index-hymn-edition-43b2ffdf4036.js")));
  await click(p,"Programs");
  await assertRetained(p);
  await p.screenshot({path:path.join(out,"new-record-retained.png")});
  console.log("New cached app retained synthetic program and attendance before offline check");
  await ctx.setOffline(true);await p.reload({waitUntil:"domcontentloaded"});
  await p.getByRole("button",{name:"Programs",exact:true}).first().waitFor({state:"visible",timeout:15000});
  if(await p.getByRole("button",{name:"Got it",exact:true}).isVisible())await click(p,"Got it");
  await click(p,"Programs");
  await assertRetained(p);
  await p.screenshot({path:path.join(out,"offline-record-retained.png")});
  const evidence=await p.evaluate(async()=>({online:navigator.onLine,cacheNames:await caches.keys(),scriptCached:!!(await caches.match("/assets/index-hymn-edition-43b2ffdf4036.js")),indexCached:!!(await caches.match("/index.html"))}));
  assert.equal(evidence.online,false);assert.equal(evidence.scriptCached,true);assert.equal(evidence.indexCached,true);
  fs.writeFileSync(path.join(out,"pwa-results.json"),JSON.stringify(evidence,null,2));
  console.log("PASS original cached app upgraded, new index/assets precached, old cache retired, synthetic saved program and attendance retained online and offline",evidence);
 }catch(e){await p.screenshot({path:path.join(out,"blocked-pwa-state.png")}).catch(()=>{});console.error("PWA actual state",await p.locator("body").innerText().catch(()=>"<unavailable>"));throw e;}finally{await ctx.close();await browser.close();server.close()}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
