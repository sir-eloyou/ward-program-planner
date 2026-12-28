// QA-only build variant, never use as release input. Uses real public 0.2.8 APK
// bytes, mocked release metadata because that older release predates manifests.
const fs=require("node:fs"),{createHash}=require("node:crypto");
const pkg="com.angelocaringal.wardplanner.nativepreview",repo="sir-eloyou/ward-program-planner",signer="fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c",tag="v0.2.8-rn-preview.1";
const app=JSON.parse(fs.readFileSync("app.json","utf8"));
if(app.expo.version!=="0.2.9"||app.expo.android.versionCode!==12||app.expo.android.package!==pkg)throw Error("Wrong QA base");
app.expo.version="0.2.7";app.expo.android.versionCode=10;app.expo.name="Ward Planner QA Fixture — DO NOT RELEASE";
fs.writeFileSync("app.json",JSON.stringify(app,null,2)+"\n");
const base="https://github.com/"+repo+"/releases/download/"+tag+"/";
const manifest={schemaVersion:1,repository:repo,package:pkg,signerSha256:signer,versionName:"0.2.8",versionCode:11,tag,releaseUrl:"https://github.com/"+repo+"/releases/tag/"+tag,notes:{en:["QA fixture only: published 0.2.8 APK used to exercise the real Android installer.","Bikol output, compact Preview controls and Attendance summary improvements."]},apk:{fileName:"Ward-Planner-React-Native.apk",size:66933393,sha256:"a8505e16cbfc2453789a8220156eec7ac9063b83aa929cec55fb87d9240b21f5",url:base+"Ward-Planner-React-Native.apk"}};
const raw=JSON.stringify(manifest),digest=createHash("sha256").update(raw).digest("hex");
const list=[{tag_name:tag,html_url:manifest.releaseUrl,draft:false,prerelease:true,assets:[{name:manifest.apk.fileName,state:"uploaded",size:manifest.apk.size,digest:"sha256:"+manifest.apk.sha256,browser_download_url:manifest.apk.url},{name:"ward-planner-update.json",state:"uploaded",size:raw.length,digest:"sha256:"+digest,browser_download_url:base+"ward-planner-update.json"}]}];
const js=`const manifest=${JSON.stringify(manifest)},raw=${JSON.stringify(raw)},releases=${JSON.stringify(list)};
const listUrl="https://api.github.com/repos/${repo}/releases?per_page=15",manifestUrl="${base}ward-planner-update.json";
let tested=false;
async function nativeNegative(installer){
 if(tested)return;tested=true;
 if(!installer||!await installer.qaPolicyProbe())throw Error("Native space/redirect policy probe failed");
 const bad=[{...manifest,signerSha256:"0".repeat(64)},{...manifest,package:"other.package"},{...manifest,versionCode:10},{...manifest,apk:{...manifest.apk,url:"https://example.invalid/fake.apk"}},{...manifest,apk:{...manifest.apk,size:1000000000}}];
 for(const value of bad){let passed=false;try{await installer.download(value)}catch(e){passed=e.code==="E_INTEGRITY";}if(!passed)throw Error("Native incorrect manifest accepted or unexpected rejection");await new Promise(r=>setTimeout(r,150));}
 console.log("QA_NATIVE_POLICY_PASS: space, redirect, package, signer, downgrade and size");
}
async function fetchImpl(url){if(url!==listUrl&&url!==manifestUrl)throw Error("QA metadata only");return {ok:true,status:200,headers:{get:()=>null},text:async()=>url===listUrl?JSON.stringify(releases):raw};}
module.exports={nativeNegative,fetchImpl};
`;
fs.writeFileSync("update-qa-fixture.cjs",js);
let index=fs.readFileSync("index.js","utf8");
const anchor="  const result=await UpdateCheck.checkForUpdate({current,digestText:";
if(!index.includes(anchor))throw Error("Fixture check anchor missing");
index=index.replace(anchor,"  if(automatic)try{await require('./update-qa-fixture.cjs').nativeNegative(installer);}catch(e){console.error('QA_NATIVE_POLICY_FAIL',e?.code,e?.message);}\n  const result=await UpdateCheck.checkForUpdate({current,fetchImpl:require('./update-qa-fixture.cjs').fetchImpl,digestText:");
const dl="try{await installer.download(valid);if(transferRef.current?.stage";
if(!index.includes(dl))throw Error("Fixture download anchor missing");
index=index.replace(dl,"try{await installer.download(valid);if(!await installer.qaVerifyNegative())throw Error('QA actual APK checksum/version probe failed');if(transferRef.current?.stage");
fs.writeFileSync("index.js",index);
let kotlin=fs.readFileSync("native/WardUpdateInstaller.kt","utf8");
const marker="    override fun invalidate() {";
if(!kotlin.includes(marker))throw Error("Native fixture anchor missing");
kotlin=kotlin.replace("digest.update(buffer, 0, n); output.write(buffer, 0, n)","digest.update(buffer, 0, n); output.write(buffer, 0, n); Thread.sleep(8) // QA-only progress throttle");
kotlin=kotlin.replace(marker,`    @ReactMethod
    fun qaPolicyProbe(promise: Promise) {
        promise.resolve(!hasEnoughSpace(1024L, 66933393L) &&
            hasEnoughSpace(1024L*1024L*1024L, 66933393L) &&
            !approvedUrl(URL("https://example.invalid/update.apk")) &&
            !approvedUrl(URL("http://github.com/update.apk")) &&
            approvedUrl(URL("https://release-assets.githubusercontent.com/test")))
    }
    @ReactMethod
    fun qaVerifyNegative(promise: Promise) {
        executor.execute {
            val ready=staged
            if(ready==null){promise.resolve(false);return@execute}
            var badHash=false; var badVersion=false
            try { verifyArchive(ready.file,ready.offer.copy(sha="0".repeat(64)),true) }
            catch (e:UpdateFailure) { badHash=e.code=="E_INTEGRITY" }
            try { verifyArchive(ready.file,ready.offer.copy(versionCode=ready.offer.versionCode+1),false) }
            catch(e:UpdateFailure) { badVersion=e.code=="E_INTEGRITY" }
            promise.resolve(badHash&&badVersion)
        }
    }
`+marker);
fs.writeFileSync("native/WardUpdateInstaller.kt",kotlin);
console.log("QA FIXTURE ONLY; actual public v0.2.8 APK is the download target, production app code is not changed.");
