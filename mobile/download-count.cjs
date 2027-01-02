"use strict";
// Counts public APK downloads, not unique people or installations.
const URL="https://ward-program-planner.vercel.app/api/apk-download-count";
const RELEASES="https://api.github.com/repos/sir-eloyou/ward-program-planner/releases";
const snapshot=require("./download-count-snapshot.json");
const TTL=60*60*1000;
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
// Count the same public APK assets as the server. Versioned and canonical
// download links are separate GitHub assets; do not count both as one install.
function countPublicReleases(releases,checkedAt=new Date().toISOString()){
 if(!Array.isArray(releases))throw Error("Invalid releases");
 let total=0,assets=0;
 for(const release of releases){
  const tag=release?.tag_name;
  if(release?.draft||typeof tag!=="string"||!/^v\d+\.\d+\.\d+-(?:rn-preview|preview)\.\d+$/.test(tag))continue;
  const version=tag.match(/^v\d+\.\d+\.\d+/)?.[0];
  for(const asset of Array.isArray(release.assets)?release.assets:[]){
   const name=asset?.name;
   const primary=name==="Ward-Planner-React-Native.apk"||name==="Ward-Planner-"+version+".apk";
   const legacy=tag==="v0.1.1-preview.2"&&/^app-(?:arm64-v8a|armeabi-v7a|x86_64|x86)-release\.apk$/.test(name||"");
   if(!primary&&!legacy)continue;
   if(!Number.isSafeInteger(asset.download_count)||asset.download_count<0)throw Error("Invalid count");
   total+=asset.download_count;assets++;
   if(!Number.isSafeInteger(total))throw Error("Invalid total");
  }
 }
 if(!assets)throw Error("No public APK assets");
 // GitHub's current release list cannot include removed assets retained by the server.
 return {status:"stale",totalDownloads:total,checkedAt};
}
async function bounded(fn,ms){
 const controller=typeof AbortController!=="undefined"?new AbortController():null;
 let timer;
 try{return await Promise.race([
  fn(controller?.signal),
  new Promise((_,reject)=>{timer=setTimeout(()=>{controller?.abort();reject(Error("timeout"));},ms);})
 ]);}finally{clearTimeout(timer);}
}
async function json(fetchImpl,url,signal,accept){
 const r=await fetchImpl(url,{method:"GET",headers:{Accept:accept},...(signal?{signal}:{})});
 if(!r.ok)throw Error("unavailable");
 const text=await r.text();if(text.length>4*1024*1024)throw Error("invalid");
 return JSON.parse(text);
}
async function fetchGithubCount(fetchImpl){
 return bounded(async signal=>{
  const releases=[];
  for(let page=1;page<=5;page++){
   const batch=await json(fetchImpl,RELEASES+"?per_page=100&page="+page,signal,"application/vnd.github+json");
   if(!Array.isArray(batch))throw Error("invalid");
   releases.push(...batch);
   if(batch.length<100)return countPublicReleases(releases);
  }
  throw Error("Release list incomplete");
 },12000);
}
async function fetchCount(fetchImpl=global.fetch){
 let server=null;
 try{
  server=await bounded(async signal=>parseCount(await json(fetchImpl,URL,signal,"application/json")),8000);
  if(server?.status==="ok")return server;
 }catch{}
 try{
  const fallback=await fetchGithubCount(fetchImpl);
  return server?mergeCount(server,fallback):fallback;
 }catch{
  if(server)return server;
  throw Error("Count unavailable");
 }
}
module.exports={snapshot,URL,RELEASES,TTL,parseCount,mergeCount,fresh,countPublicReleases,fetchGithubCount,fetchCount};
