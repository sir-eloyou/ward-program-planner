// Read-only update metadata for the official Ward Planner native preview channel.
// Downloads are user-initiated in the browser; Android performs install signature checks.
const config=require("./app.json").expo;
const REPO="sir-eloyou/ward-program-planner";
const PACKAGE="com.angelocaringal.wardplanner.nativepreview";
const SIGNER="fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c";
const APK_NAME="Ward-Planner-React-Native.apk";
const MANIFEST_NAME="ward-planner-update.json";
const API="https://api.github.com/repos/"+REPO+"/releases?per_page=15";
const CURRENT=Object.freeze({versionName:config.version,versionCode:config.android.versionCode,tag:"v"+config.version+"-rn-preview.1",package:PACKAGE,signerSha256:SIGNER});
function runtimeCurrent(info){
 const name=String(info?.nativeApplicationVersion||"");const code=String(info?.nativeBuildVersion||"");
 if(info?.applicationId!==PACKAGE||!parseTag("v"+name+"-rn-preview.1")||!/^\d{1,10}$/.test(code)||!validCode(Number(code)))return null;
 return {versionName:name,versionCode:Number(code),tag:"v"+name+"-rn-preview.1",package:PACKAGE,signerSha256:SIGNER};
}
const CHECK_INTERVAL_MS=12*60*60*1000;
const CACHE_MAX_AGE_MS=7*24*60*60*1000;
const MAX_APK=512*1024*1024, MAX_JSON=512*1024, MAX_MANIFEST=4096;
const SHA=/^[0-9a-f]{64}$/;
const parseTag=tag=>{
 if(typeof tag!=="string"||tag.length>64)return null;
 const m=/^v(0|[1-9]\d{0,5})\.(0|[1-9]\d{0,5})\.(0|[1-9]\d{0,5})-rn-preview\.([1-9]\d{0,5})$/.exec(tag);
 return m?m.slice(1).map(Number):null;
};
function compareTag(a,b){
 const x=parseTag(a),y=parseTag(b);if(!x||!y)return null;
 for(let i=0;i<4;i++)if(x[i]!==y[i])return x[i]>y[i]?1:-1;
 return 0;
}
const versionOf=tag=>{const v=parseTag(tag);return v?v.slice(0,3).join("."):null;};
const urlFor=(tag,name)=>"https://github.com/"+REPO+"/releases/download/"+tag+"/"+name;
const releaseUrl=tag=>"https://github.com/"+REPO+"/releases/tag/"+tag;
const validCode=v=>Number.isSafeInteger(v)&&v>0&&v<=2100000000;
const validSize=v=>Number.isSafeInteger(v)&&v>0&&v<=MAX_APK;
const validDate=v=>Number.isSafeInteger(v)&&v>=0;
const hexDigest=d=>typeof d==="string"&&d.startsWith("sha256:")&&SHA.test(d.slice(7))?d.slice(7):null;
const NOTE_LANGS=["en","tl","ceb","bik"];
function validNotes(notes){
 if(!notes||typeof notes!=="object"||Array.isArray(notes)||Object.keys(notes).some(k=>!NOTE_LANGS.includes(k)))return null;
 const out={};
 for(const lang of NOTE_LANGS){
  if(notes[lang]===undefined)continue;
  const list=notes[lang];
  if(!Array.isArray(list)||list.length<1||list.length>4)return null;
  if(list.some(v=>typeof v!=="string"||v.length<1||v.length>180||v.trim()!==v||
      /[<>\x00-\x1f\x7f]/.test(v)||/https?:|www\.|javascript:|:\/\/|\]\(/i.test(v)))return null;
  out[lang]=list.slice();
 }
 return out.en?.length?out:null;
}
function validInstalledNotes(value,current){
 if(!current||!value||value.versionName!==current.versionName||value.versionCode!==current.versionCode)return null;
 return validNotes(value.notes);
}
function validManifest(value,current=CURRENT){
 if(!value||value.schemaVersion!==1||value.repository!==REPO||value.package!==PACKAGE||value.signerSha256!==SIGNER||
    !validCode(value.versionCode)||!validCode(current.versionCode)||value.versionCode<=current.versionCode||
    compareTag(value.tag,current.tag)!==1||versionOf(value.tag)!==value.versionName||
    value.releaseUrl!==releaseUrl(value.tag))return null;
 const notes=validNotes(value.notes);if(!notes)return null;
 const a=value.apk;
 if(!a||a.fileName!==APK_NAME||a.url!==urlFor(value.tag,APK_NAME)||!validSize(a.size)||!SHA.test(a.sha256||""))return null;
 return {schemaVersion:1,repository:REPO,package:PACKAGE,signerSha256:SIGNER,versionCode:value.versionCode,versionName:value.versionName,tag:value.tag,releaseUrl:value.releaseUrl,notes,
  apk:{fileName:APK_NAME,url:a.url,size:a.size,sha256:a.sha256}};
}
function assetFor(release,name,limit){
 if(!Array.isArray(release.assets)||release.assets.length>30)return null;
 const entries=release.assets.filter(a=>a?.name===name);
 if(entries.length!==1)return null;
 const a=entries[0],sha=hexDigest(a.digest);
 if(a.state!=="uploaded"||a.browser_download_url!==urlFor(release.tag_name,name)||!Number.isSafeInteger(a.size)||a.size<=0||a.size>limit||!sha)return null;
 return {url:a.browser_download_url,size:a.size,sha256:sha};
}
class CheckError extends Error{constructor(status){super(status);this.status=status;}}
async function fetchText(fetchImpl,url,limit,timeout=6000){
 const control=typeof AbortController!=="undefined"?new AbortController():null;
 let timer;
 try{
  return await Promise.race([
   (async()=>{
     const r=await fetchImpl(url,{method:"GET",headers:{Accept:"application/json","User-Agent":"WardPlanner-Android-Preview/1"},credentials:"omit",cache:"no-store",...(control?{signal:control.signal}:{})});
     if(r.status===429||(r.status===403&&r.headers?.get?.("x-ratelimit-remaining")==="0"))throw new CheckError("rate-limited");
     if(!r.ok)throw new CheckError("unavailable");
     const length=Number(r.headers?.get?.("content-length"));if(Number.isFinite(length)&&length>limit)throw new CheckError("invalid");
     const text=await r.text();if(typeof text!=="string"||text.length>limit)throw new CheckError("invalid");
     return text;
   })(),
   new Promise((_,reject)=>{timer=setTimeout(()=>{control?.abort();reject(new CheckError("offline"));},timeout);})
  ]);
 }catch(e){if(e instanceof CheckError)throw e;throw new CheckError("offline");}
 finally{clearTimeout(timer);}
}
async function checkForUpdate({fetchImpl=global.fetch,digestText,current=CURRENT,timeout=6000}={}){
 if(typeof fetchImpl!=="function"||typeof digestText!=="function")return {status:"unavailable"};
 try{
  const text=await fetchText(fetchImpl,API,MAX_JSON,timeout);
  let releases;try{releases=JSON.parse(text)}catch{return {status:"invalid"};}
  if(!Array.isArray(releases)||releases.length>30)return {status:"invalid"};
  const later=releases.filter(r=>r&&r.draft===false&&r.prerelease===true&&compareTag(r.tag_name,current.tag)===1);
  if(!later.length)return {status:"none"};
  later.sort((a,b)=>compareTag(b.tag_name,a.tag_name));
  for(const release of later.slice(0,3)){
   if(release.html_url!==releaseUrl(release.tag_name))continue;
   const manifestAsset=assetFor(release,MANIFEST_NAME,MAX_MANIFEST),apk=assetFor(release,APK_NAME,MAX_APK);
   if(!manifestAsset||!apk)continue;
   const raw=await fetchText(fetchImpl,manifestAsset.url,MAX_MANIFEST,timeout);
   // Manifest generation is deliberately ASCII-only. Verify exact bytes against
   // the GitHub release asset digest before parsing it.
   if(!/^[\x00-\x7f]*$/.test(raw)||raw.length!==manifestAsset.size||await digestText(raw)!==manifestAsset.sha256)continue;
   let m;try{m=JSON.parse(raw)}catch{continue;}
   const valid=validManifest(m,current);
   if(!valid||valid.tag!==release.tag_name||valid.apk.url!==apk.url||valid.apk.size!==apk.size||valid.apk.sha256!==apk.sha256)continue;
   return {status:"update",offer:valid};
  }
  return {status:"invalid"};
 }catch(e){return {status:e instanceof CheckError?e.status:"unavailable"};}
}
const emptyPrefs=()=>({schemaVersion:1,lastAttemptAt:0,lastPromptedCode:0,seenWhatsNewCode:0,cachedAt:0,offer:null});
function readPrefs(raw,current=CURRENT,now=Date.now()){
 let p;try{p=typeof raw==="string"?JSON.parse(raw):raw}catch{return emptyPrefs();}
 if(!p||p.schemaVersion!==1)return emptyPrefs();
 const safe=emptyPrefs();
 if(validDate(p.lastAttemptAt)&&p.lastAttemptAt<=now)safe.lastAttemptAt=p.lastAttemptAt;
 if(validCode(p.lastPromptedCode))safe.lastPromptedCode=p.lastPromptedCode;
 if(validCode(p.seenWhatsNewCode))safe.seenWhatsNewCode=p.seenWhatsNewCode;
 const offer=validManifest(p.offer,current);
 if(offer&&validDate(p.cachedAt)&&now>=p.cachedAt&&now-p.cachedAt<=CACHE_MAX_AGE_MS){safe.offer=offer;safe.cachedAt=p.cachedAt;}
 return safe;
}
function startupDue(prefs,now=Date.now()){return !prefs.lastAttemptAt||now<prefs.lastAttemptAt||now-prefs.lastAttemptAt>=CHECK_INTERVAL_MS;}
function applyCheck(prefs,result,{automatic=false,now=Date.now()}={}){
 const p={...prefs,lastAttemptAt:now};
 if(result.status==="update"){
  p.offer=result.offer;p.cachedAt=now;
  const prompt=automatic&&result.offer.versionCode>p.lastPromptedCode;
  if(prompt)p.lastPromptedCode=result.offer.versionCode;
  return {prefs:p,prompt};
 }
 if(result.status==="none"){p.offer=null;p.cachedAt=0;}
 // Stale/offline results never trigger a new prompt.
 return {prefs:p,prompt:false};
}
module.exports={REPO,PACKAGE,SIGNER,APK_NAME,MANIFEST_NAME,API,CURRENT,CHECK_INTERVAL_MS,CACHE_MAX_AGE_MS,parseTag,compareTag,versionOf,urlFor,releaseUrl,runtimeCurrent,validNotes,validInstalledNotes,validManifest,checkForUpdate,readPrefs,startupDue,applyCheck,emptyPrefs};
