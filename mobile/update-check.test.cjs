const assert=require("node:assert/strict"),{createHash}=require("node:crypto"),u=require("./update-check.cjs");
const sha=s=>createHash("sha256").update(s).digest("hex");
const notes=require("./update-notes.json");
const installed=u.runtimeCurrent({applicationId:u.PACKAGE,nativeApplicationVersion:u.CURRENT.versionName,nativeBuildVersion:String(u.CURRENT.versionCode)});
assert.deepEqual(installed,u.CURRENT);
assert.equal(u.runtimeCurrent({applicationId:"bad",nativeApplicationVersion:"0.2.9",nativeBuildVersion:"12"}),null);
assert.equal(u.runtimeCurrent({applicationId:u.PACKAGE,nativeApplicationVersion:"0.2.9",nativeBuildVersion:"bogus"}),null);
assert(u.validInstalledNotes(notes,installed));assert.equal(u.validInstalledNotes(notes,{...installed,versionCode:installed.versionCode+1}),null);
const old={tag_name:"v0.2.8-rn-preview.1",draft:false,prerelease:true,assets:[],html_url:u.releaseUrl("v0.2.8-rn-preview.1")};
const next={schemaVersion:1,repository:u.REPO,package:u.PACKAGE,signerSha256:u.SIGNER,versionName:"0.3.0",versionCode:installed.versionCode+1,tag:"v0.3.0-rn-preview.1",releaseUrl:u.releaseUrl("v0.3.0-rn-preview.1"),notes:{en:["New review features."],bik:["Bag-ong pagbabago."]},apk:{fileName:u.APK_NAME,size:66933393,sha256:"a".repeat(64),url:u.urlFor("v0.3.0-rn-preview.1",u.APK_NAME)}};
const valid=u.validManifest(next,installed);assert.deepEqual(valid,next);
function fixture(m=next,opts={}){
 const raw=opts.raw??JSON.stringify(m);
 const rel={tag_name:next.tag,draft:false,prerelease:true,html_url:next.releaseUrl,assets:[
  {name:u.APK_NAME,state:"uploaded",size:next.apk.size,digest:"sha256:"+next.apk.sha256,browser_download_url:next.apk.url},
  {name:u.MANIFEST_NAME,state:"uploaded",size:raw.length,digest:"sha256:"+sha(raw),browser_download_url:u.urlFor(next.tag,u.MANIFEST_NAME)}
 ]};
 opts.mutate?.(rel);
 const calls=[];
 const fetchImpl=async(url,request)=>{
  calls.push(url);assert.equal(request.method,"GET");assert.equal(request.credentials,"omit");assert(!request.headers.Authorization);assert.equal(request.headers["User-Agent"],"WardPlanner-Android-Preview/1");
  const isList=url===u.API;assert(isList||url===u.urlFor(next.tag,u.MANIFEST_NAME),"unexpected fetch "+url);
  const status=isList?(opts.status??200):200;
  return {status,ok:status===200,headers:{get:key=>opts.remaining===0&&key==="x-ratelimit-remaining"?"0":null},text:async()=>isList?JSON.stringify(opts.list??[old,rel]):raw};
 };
 return {calls,fetchImpl};
}
async function test(m=next,opts={}){
 const x=fixture(m,opts),result=await u.checkForUpdate({current:installed,digestText:async s=>sha(s),fetchImpl:x.fetchImpl,timeout:100});
 return {result,calls:x.calls};
}
(async()=>{
 assert.equal(u.compareTag("v0.2.10-rn-preview.1","v0.2.9-rn-preview.1"),1);
 assert.equal(u.compareTag("v0.2.9-rn-preview.2","v0.2.9-rn-preview.1"),1);
 assert.equal(u.compareTag("v0.2.9-rn-preview.1","v0.2.9-rn-preview.1"),0);
 assert.equal(u.compareTag("v0.2.8-rn-preview.1","v0.2.9-rn-preview.1"),-1);
 assert.equal(u.compareTag("v0.2.09-rn-preview.1","v0.2.9-rn-preview.1"),null);
 const yes=await test();assert.equal(yes.result.status,"update");assert.equal(yes.result.offer.apk.url,next.apk.url);assert.equal(yes.calls.length,2);
 const none=await test(next,{list:[old,{...old,tag_name:installed.tag},{...old,tag_name:next.tag,draft:true},{...old,tag_name:next.tag,prerelease:false}]});
 assert.equal(none.result.status,"none");assert.equal(none.calls.length,1);
 for(const bad of [
  {...next,versionCode:12},{...next,versionCode:11},{...next,versionName:"0.2.8"},{...next,package:"evil.app"},
  {...next,signerSha256:"b".repeat(64)},{...next,repository:"other/repo"},{...next,releaseUrl:"https://evil.test"},
  {...next,apk:{...next.apk,url:"https://evil.test/apk"}},{...next,apk:{...next.apk,sha256:"b".repeat(64)}},
  {...next,apk:{...next.apk,size:900000000}},{...next,notes:{en:["Read https://example.test"]}},{...next,notes:{en:["<script>"]}},
  {...next,notes:{en:["Open www.example.test"]}},{...next,notes:{en:["line\nline"]}},{...next,notes:{en:["x".repeat(181)]}},{...next,notes:{bik:["missing English"]}},
 ]) assert.equal((await test(bad)).result.status,"invalid",JSON.stringify(bad));
 assert.equal((await test(next,{raw:"{malformed json"})).result.status,"invalid");
 assert.equal((await test(next,{mutate:r=>r.assets[1].digest="sha256:"+"b".repeat(64)})).result.status,"invalid");
 assert.equal((await test(next,{mutate:r=>r.assets[0].browser_download_url="https://evil.test/apk"})).result.status,"invalid");
 assert.equal((await test(next,{mutate:r=>r.assets.push(r.assets[0])})).result.status,"invalid");
 assert.equal((await test(next,{status:403,remaining:0})).result.status,"rate-limited");
 assert.equal((await test(next,{status:429})).result.status,"rate-limited");
 assert.equal((await test(next,{status:500})).result.status,"unavailable");
 assert.equal((await u.checkForUpdate({current:installed,digestText:async s=>sha(s),fetchImpl:async()=>{throw Error("offline")},timeout:20})).status,"offline");
 assert.equal((await u.checkForUpdate({current:installed,digestText:async s=>sha(s),fetchImpl:()=>new Promise(()=>{}),timeout:20})).status,"offline");
 const now=1000000000;const base=u.emptyPrefs();
 assert(u.startupDue(base,now));
 const first=u.applyCheck(base,yes.result,{automatic:true,now});assert.equal(first.prompt,true);
 assert.equal(first.prefs.lastPromptedCode,next.versionCode);assert.equal(first.prefs.offer.versionCode,next.versionCode);
 assert(!u.startupDue(first.prefs,now+100));
 assert.equal(u.applyCheck(first.prefs,yes.result,{automatic:true,now:now+u.CHECK_INTERVAL_MS}).prompt,false);
 assert.equal(u.applyCheck(first.prefs,{status:"offline"},{automatic:true,now:now+1}).prompt,false);
 assert.equal(u.readPrefs(JSON.stringify(first.prefs),installed,now+u.CACHE_MAX_AGE_MS+1).offer,null);
 assert.equal(u.readPrefs(JSON.stringify({...first.prefs,seenWhatsNewCode:12}),installed,now).seenWhatsNewCode,12);
 assert.equal(u.readPrefs(JSON.stringify({...first.prefs,offer:{...next,apk:{...next.apk,url:"https://evil.test"}}}),installed,now).offer,null);
 assert.equal(u.applyCheck(first.prefs,{status:"none"},{automatic:true,now}).prefs.offer,null);
 // Explicit current version never prompts for a same/older release.
 assert.equal(u.validManifest({...next,versionCode:12},installed),null);
 console.log("PASS native updater runtime version, monotonic version/preview tags, current/older/newer, exact repo/package/signer/hash/size/URL, plain bounded notes, bad metadata and spoof rejection, offline/rate-limit/timeout, cached checks and once-per-version prompt/notes");
})().catch(e=>{console.error(e);process.exitCode=1});
