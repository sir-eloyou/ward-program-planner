const REPO = "sir-eloyou/ward-program-planner";
const API = "https://api.github.com/repos/"+REPO+"/releases?per_page=100";
const ASSET = "Ward-Planner-React-Native.apk";
const TAG = /^v\d{1,3}\.\d{1,3}\.\d{1,3}-rn-preview\.\d{1,3}$/;
const FRESH=600_000, STALE=3_600_000, RETRY=60_000;
export function extractCounts(releases){
 if(!Array.isArray(releases))throw Error("Invalid release response");
 const counts=[];
 for(const item of releases){
  if(item?.draft || !TAG.test(item?.tag_name||"") || !Array.isArray(item.assets))continue;
  const exact="https://github.com/"+REPO+"/releases/download/"+item.tag_name+"/"+ASSET;
  const asset=item.assets.find(a=>a?.name===ASSET&&a.state==="uploaded"&&a.browser_download_url===exact&&Number.isSafeInteger(a.download_count)&&a.download_count>=0);
  if(asset&&!counts.some(x=>x.tag===item.tag_name))counts.push({tag:item.tag_name,downloads:asset.download_count});
 }
 return counts;
}
export function createReader(fetcher=fetch,now=Date.now){
 let cached=null, failed=-Infinity, inflight=null;
 const getStale=()=>cached&&now()-cached.at<=STALE?{...cached.value,status:"stale"}:{status:"unavailable",counts:[]};
 return async function read(){
  if(cached&&now()-cached.at<FRESH)return cached.value;
  if(now()-failed<RETRY)return getStale();
  if(inflight)return inflight;
  inflight=(async()=>{
   try{
    const res=await fetcher(API,{headers:{Accept:"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"Ward-Planner-APK-Count"},redirect:"error",signal:AbortSignal.timeout(6000)});
    if(!res.ok)throw Error("GitHub count unavailable");
    const value={status:"ok",counts:extractCounts(await res.json()),checkedAt:new Date(now()).toISOString()};
    cached={at:now(),value};return value;
   }catch{
    failed=now();return getStale();
   }finally{inflight=null;}
  })();
  return inflight;
 };
}
const read=createReader();
export default async function apkDownloadCount(req,res){
 res.setHeader("Content-Type","application/json; charset=utf-8");
 res.setHeader("X-Content-Type-Options","nosniff");
 if(req.method!=="GET"||new URL(req.url,"https://ward-program-planner.vercel.app").search){
  res.setHeader("Cache-Control","no-store");
  return res.status(req.method!=="GET"?405:400).end(JSON.stringify({status:"unavailable",counts:[]}));
 }
 const value=await read();
 const good=value.status==="ok";
 res.setHeader("Cache-Control",good?"public, max-age=60":"public, max-age=30");
 res.setHeader("Vercel-CDN-Cache-Control",good?"public, s-maxage=600, stale-while-revalidate=1200":"public, s-maxage=60");
 return res.status(200).end(JSON.stringify(value));
}
