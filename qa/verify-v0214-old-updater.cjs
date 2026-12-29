// Validate exact generated v0.2.14 metadata with unchanged public v0.2.12 updater parser.
// Local synthetic GitHub release listing only; actual public HTTP is verified after publication.
const assert=require("node:assert/strict"),fs=require("node:fs"),{createHash}=require("node:crypto"),path=require("node:path");
const u=require(path.resolve(process.argv[2],"update-check.cjs"));
const apkFile=process.argv[3],manifestFile=process.argv[4];
const raw=fs.readFileSync(manifestFile,"ascii"),m=JSON.parse(raw),bytes=fs.readFileSync(apkFile);
const sha=x=>createHash("sha256").update(x).digest("hex");
const baseVersion=process.argv[5];assert(['0.2.12','0.2.13'].includes(baseVersion));assert.equal(u.CURRENT.versionName,baseVersion);assert.equal(u.CURRENT.versionCode,baseVersion==='0.2.12'?15:16);
assert.equal(m.versionName,"0.2.14");assert.equal(m.versionCode,17);assert.equal(m.apk.size,bytes.length);assert.equal(m.apk.sha256,sha(bytes));
assert.deepEqual(u.validManifest(m),m);
const url=u.urlFor(m.tag,u.MANIFEST_NAME),listing=[{tag_name:m.tag,html_url:m.releaseUrl,draft:false,prerelease:true,assets:[{name:u.APK_NAME,state:"uploaded",browser_download_url:m.apk.url,size:m.apk.size,digest:"sha256:"+m.apk.sha256},{name:u.MANIFEST_NAME,state:"uploaded",browser_download_url:url,size:Buffer.byteLength(raw),digest:"sha256:"+sha(raw)}]}];
(async()=>{const r=await u.checkForUpdate({fetchImpl:async request=>{assert([u.API,url].includes(request));return {ok:true,status:200,headers:{get:()=>null},text:async()=>request===u.API?JSON.stringify(listing):raw}},digestText:async x=>sha(x)});assert.equal(r.status,"update");assert.deepEqual(r.offer,m);console.log("PASS exact released "+baseVersion+" updater JSON parser accepts actual v0.2.14 manifest and signed APK digest/size (local prepublication metadata fixture; native old API29 verifier is separately known broken).");})().catch(e=>{console.error(e);process.exitCode=1});
