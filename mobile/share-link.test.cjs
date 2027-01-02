const assert=require("node:assert/strict");
const {Readable}=require("node:stream");
const {webcrypto,randomBytes,createHash}=require("node:crypto");
const {gunzipSync}=require("node:zlib");
const {secureProgramLink,serializeDocument,offlineLink,publicDocument,SHARE_ORIGIN}=require("./share-link");
const docs=[],store=new Map(),seenIds=[];
const publicSample={title:"Synthetic public handout",meta:"QA Ward · Sunday · Attendance: 10",script:false,l:0,paperStyle:{frame:1,mark:1},
 rows:[["Opening hymn","Synthetic hymn"],["Speaker","Synthetic speaker"]],
 localId:"PRIVATE_LOCAL_ID",notes:"PRIVATE_NOTE_SENTINEL",members:[{name:"PRIVATE_MEMBER_SENTINEL"}],hiddenItems:["PRIVATE_HIDDEN_SENTINEL"]};
const opts={randomBytes:async n=>new Uint8Array(randomBytes(n)),digest:key=>webcrypto.subtle.digest("SHA-256",key)};
(async()=>{
 const {default:proxy}=await import("../web-preview/api/program.mjs");
 const original=global.fetch;
 let conflict=false;
 function upstream(url,init){
  assert.equal(new URL(url).origin,"https://ward-program-planner.netlify.app");
  const id=new URL(url).searchParams.get("id");
  if(init.method==="POST"){
   assert.equal(init.headers.Origin,"https://ward-program-planner.netlify.app");assert.equal(init.headers["Content-Type"],"application/octet-stream");
   seenIds.push(id);const bytes=Buffer.from(init.body);
   if(conflict){conflict=false;return Promise.resolve(new Response(null,{status:409}));}
   assert(!store.has(id),"snapshot overwrite");store.set(id,bytes);
   return Promise.resolve(new Response(null,{status:201}));
  }
  const found=store.get(id);return Promise.resolve(new Response(found||null,{status:found?200:404}));
 }
 async function viaProxy(url,init={}){
  const req=Readable.from(init.body?[Buffer.from(init.body)]:[]);req.url=new URL(url).pathname+new URL(url).search;req.method=init.method||"GET";
  req.headers={host:new URL(url).host,"content-type":init.headers?.["Content-Type"],origin:init.headers?.Origin};
  let status=200,body,headers={};
  const res={status(n){status=n;return this;},setHeader(k,v){headers[k]=v;return this;},end(b){body=b;return this;}};
  try{global.fetch=upstream;await proxy(req,res);}finally{global.fetch=original;}
  return new Response(body||null,{status,headers});
 }
 const raw=serializeDocument(publicSample);
 assert(!Buffer.from(raw).toString().includes("PRIVATE_"));
 const blocked=await viaProxy(SHARE_ORIGIN+"/.netlify/functions/program?id="+"a".repeat(64),{method:"POST",body:Buffer.from("none"),headers:{"Content-Type":"application/octet-stream"}});assert.equal(blocked.status,403);
 const link=await secureProgramLink(raw,{...opts,fetchImpl:viaProxy});
 assert.match(link,new RegExp("^https://ward-program-planner\\.vercel\\.app/#[s][A-Za-z0-9_-]{22}$"));
 const key=Buffer.from(new URL(link).hash.slice(2),"base64url"),id=createHash("sha256").update(key).digest("hex");
 assert.equal(key.length,16);
 assert(store.has(id));const body=store.get(id);
 assert(!body.includes(Buffer.from("Synthetic public handout")));
 const aes=await webcrypto.subtle.importKey("raw",key,"AES-GCM",false,["decrypt"]);
 const decipher=await webcrypto.subtle.decrypt({name:"AES-GCM",iv:body.subarray(0,12)},aes,body.subarray(12));
 assert.deepEqual(JSON.parse(gunzipSync(Buffer.from(decipher))),publicDocument(publicSample));
 const get=await viaProxy(SHARE_ORIGIN+"/.netlify/functions/program?id="+id);assert.equal(get.status,200);assert.equal(get.headers.get("Cache-Control"),"private, no-store");
 const wrong=Buffer.from(key);wrong[0]^=1;
 await assert.rejects(webcrypto.subtle.decrypt({name:"AES-GCM",iv:body.subarray(0,12)},await webcrypto.subtle.importKey("raw",wrong,"AES-GCM",false,["decrypt"]),body.subarray(12)));
 conflict=true;
 const scriptDoc={...publicSample,script:true,title:"Synthetic conductor script",rows:[["Welcome","Welcome to the synthetic QA meeting."]]};
 const scriptLink=await secureProgramLink(serializeDocument(scriptDoc),{...opts,fetchImpl:viaProxy});
 assert.notEqual(seenIds.at(-1),seenIds.at(-2));
 const offline=offlineLink(raw);assert(offline.includes("#program-v1="));
 await assert.rejects(secureProgramLink(raw,{...opts,fetchImpl:async()=>new Response(null,{status:403})}),/unavailable/);
 const bikolDoc={...publicSample,l:3,title:"Pagtipon para sa Sacramento",meta:"Synthetic QA · Draft na pagsalin sa Bikol",rows:[["Pag-abiabi","Inaabiabi mi po kamo."],["Himno para sa Sacramento","Bikol (Bicolano) · #16 · An Paratubos Nagadan"]]};
 const bikolRaw=serializeDocument(bikolDoc),bikolLink=await secureProgramLink(bikolRaw,{...opts,fetchImpl:viaProxy}),bikolOffline=offlineLink(bikolRaw);
 assert.equal(JSON.parse(Buffer.from(bikolRaw)).l,3);assert(!Buffer.from(bikolRaw).toString().includes("PRIVATE_"));
 assert.throws(()=>serializeDocument({...publicSample,l:4}),/Invalid share document/);
 console.log("PASS exact live proxy Origin gate, 128-bit encrypted capability, independent decrypt, collision retry, wrong key rejection, whitelist, explicit offline link");
 if(process.env.BROWSER_SHARE_QA==="1"){
  const {chromium}=require("playwright");
  const browser=await chromium.launch({args:["--no-sandbox"]});
  const fs=require("node:fs");fs.mkdirSync("../share-evidence",{recursive:true});
  const context=await browser.newContext({viewport:{width:390,height:844},serviceWorkers:"block",reducedMotion:"reduce"});
  const reads=[];
  await context.route("**/*",async route=>{
   const req=route.request(),u=new URL(req.url());
   if(u.origin!==SHARE_ORIGIN||req.method()!=="GET"){return route.abort();}
   if(u.pathname==="/.netlify/functions/program"||u.pathname==="/api/program"){
    const i=u.searchParams.get("id"),cipher=store.get(i);reads.push(i);
    return route.fulfill({status:cipher?200:404,contentType:"application/octet-stream",body:cipher||Buffer.alloc(0)});
   }
   return route.continue();
  });
  try{
   const page=await context.newPage();
   for(const [name,target,title] of [["short-handout",link,publicSample.title],["short-script",scriptLink,scriptDoc.title],["offline-handout",offline,publicSample.title],["bikol-short",bikolLink,bikolDoc.title],["bikol-offline",bikolOffline,bikolDoc.title]]){
    await page.goto(target,{waitUntil:"domcontentloaded"});
    // Only exact previously verified web readers are accepted during approved
    // deployment rollover. Verify actual asset bytes, not just its filename.
    const readerAsset=new URL(await page.locator('script[type="module"]').first().getAttribute("src"),SHARE_ORIGIN);
    const approvedReaders={
      "/assets/index-bikol-refined-41bc7ba8b3f0.js":"953f53b6052debcc533d4229a774d559fac158b04f92ebf4a58e9602b6bbe55a",
      "/assets/index-bikol-preview-79c24debb5fc.js":"732143a551affb37739bac2abcb6a3733b6b75b8e11b53dcb30c9ba788469820",
      "/assets/index-bikol-planner-37e75b7d3007.js":"63f77b280a46d0586546416420bbfef0adf728b189089b4b635135a57852992b",
      "/assets/index-bikol-nav-2f6b5ad5eab7.js":"360aad09a6122819d18d04fa4d78e4c6fc1b0e386a39c34ebef1cfa21821591a",
      // v0.2.22 web deployment; exact live reader bytes verified before adding.
      "/assets/index-print-border-cc1c436d7e64.js":"fc1ec5d4478118a5e352b580bc22661806929210f31953259b6e99eff45acaf9"
    };
    assert.equal(readerAsset.origin,SHARE_ORIGIN);
    assert(approvedReaders[readerAsset.pathname],"Production reader changed; refresh exact deployment evidence before claiming compatibility.");
    const readerResponse=await page.request.get(readerAsset.href);
    assert(readerResponse.ok(),"Approved public reader asset unavailable");
    assert.equal(createHash("sha256").update(await readerResponse.body()).digest("hex"),approvedReaders[readerAsset.pathname]);
    console.log("Verified active public reader",readerAsset.pathname,approvedReaders[readerAsset.pathname]);
    await page.getByRole("heading",{name:title,exact:true}).waitFor({timeout:25000});
    const advisory=page.getByRole("button",{name:"Got it",exact:true});if(await advisory.isVisible())await advisory.click();
    await page.getByText(name.startsWith("bikol-")?"Inaabiabi mi po kamo.":name==="short-script"?"Welcome to the synthetic QA meeting.":"Synthetic hymn",{exact:true}).waitFor();
    assert(!(await page.locator("body").innerText()).includes("PRIVATE_"));
    await page.screenshot({path:"../share-evidence/"+name+".png",fullPage:true});
   }
   assert.equal(reads.length,3,"offline link should not request storage");
   await page.goto(SHARE_ORIGIN+"/#s"+wrong.toString("base64url"));
   await page.getByText(/Check your connection and reload/).waitFor({timeout:25000});
   console.log("PASS deployed public reader: short handout, short script, self-contained offline copy, Bikol short/offline handout, invalid key rejected; no production POST");
  }finally{await browser.close();}
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
