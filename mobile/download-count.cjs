"use strict";
// The website and app share the same public, read-only APK count endpoint.
// It counts primary APK downloads across releases, not unique installations.
const URL="https://ward-program-planner.vercel.app/api/apk-download-count";
const TTL=12*60*60*1000;
function parseCount(value){
 if(!value||!["ok","stale"].includes(value.status)||value.scope!=="public-primary-apk-downloads"||
    !Number.isSafeInteger(value.totalDownloads)||value.totalDownloads<0||
    typeof value.checkedAt!=="string"||!Number.isFinite(Date.parse(value.checkedAt)))return null;
 return {status:value.status,totalDownloads:value.totalDownloads,checkedAt:value.checkedAt};
}
function mergeCount(previous,incoming){
 const a=parseCount(previous),b=parseCount(incoming);
 if(!b||a&&b.totalDownloads<a.totalDownloads)return a?{...a,status:"stale"}:null;
 return b;
}
function fresh(value,now=Date.now()){
 const c=parseCount(value),time=c?Date.parse(c.checkedAt):0;
 return !!c&&c.status==="ok"&&time<=now&&now-time<TTL;
}
async function fetchCount(fetchImpl=global.fetch){
 const controller=typeof AbortController!=="undefined"?new AbortController():null;
 let timer;
 try{
  const data=await Promise.race([
   (async()=>{const r=await fetchImpl(URL,{method:"GET",credentials:"omit",headers:{Accept:"application/json"},...(controller?{signal:controller.signal}:{})});
     if(!r.ok)throw Error("unavailable");const text=await r.text();if(text.length>65536)throw Error("invalid");
     const v=parseCount(JSON.parse(text));if(!v)throw Error("invalid");return v;})(),
   new Promise((_,reject)=>{timer=setTimeout(()=>{controller?.abort();reject(Error("timeout"));},12000);})
  ]);return data;
 }finally{clearTimeout(timer);}
}
module.exports={URL,TTL,parseCount,mergeCount,fresh,fetchCount};
