// All released public primary APK download events, never unique installations.
// Versioned RN aliases are historical official web delivery links; only verified
// same-size, same-digest canonical pairs count. Arbitrary mirrors/test assets do not.
const REPO="sir-eloyou/ward-program-planner";
const RELEASES=new URL("https://api.github.com/repos/"+REPO+"/releases");
const ROOT="https://github.com/"+REPO+"/releases/download/";
const RN=/^v\d{1,3}\.\d{1,3}\.\d{1,3}-rn-preview\.\d{1,3}$/;
const FLUTTER="v0.1.1-preview.2";
const ABI=new Set(["app-arm64-v8a-release.apk","app-armeabi-v7a-release.apk","app-x86_64-release.apk"]);
const CANONICAL="Ward-Planner-React-Native.apk";
const FRESH=600_000, RETRY=60_000;
const SEED=__VERIFIED_SNAPSHOT__;
function validCount(n){return Number.isSafeInteger(n)&&n>=0}
export function extractAssets(releases){
 if(!Array.isArray(releases))throw Error("Invalid release response");
 const out=new Map();
 for(const release of releases){
  const tag=release?.tag_name;
  if(release?.draft!==false||typeof release.published_at!=="string"||!release.published_at||(!RN.test(tag||"")&&tag!==FLUTTER)||!Array.isArray(release.assets))continue;
  const valid=a=>a&&a.state==="uploaded"&&Number.isSafeInteger(a.id)&&a.id>0&&validCount(a.download_count)&&a.browser_download_url===ROOT+tag+"/"+a.name;
  const eligible=release.assets.filter(valid);
  const add=a=>{
   const prior=out.get(a.id);
   if(prior&&(prior.tag!==tag||prior.name!==a.name))throw Error("Conflicting asset identity");
   if(!prior||a.download_count>prior.downloads)out.set(a.id,{id:a.id,tag,name:a.name,downloads:a.download_count});
  };
  if(tag===FLUTTER){for(const a of eligible)if(ABI.has(a.name))add(a);continue}
  const canonical=eligible.filter(a=>a.name===CANONICAL);
  if(canonical.length!==1)continue;
  const main=canonical[0];add(main);
  const aliasName="Ward-Planner-"+tag.split("-rn-preview.")[0]+".apk";
  const copies=eligible.filter(a=>a.name===aliasName&&a.id!==main.id&&Number.isSafeInteger(a.size)&&a.size>0&&a.size===main.size&&typeof main.digest==="string"&&/^sha256:[a-f0-9]{64}$/.test(main.digest)&&a.digest===main.digest);
  if(copies.length===1)add(copies[0]);
 }
 return [...out.values()];
}
function summarize(assets,status,checkedAt,retainedAssets=0){
 const counts=new Map();let totalDownloads=0;
 for(const a of assets){
  totalDownloads+=a.downloads;const sum=(counts.get(a.tag)||0)+a.downloads;
  if(!validCount(totalDownloads)||!validCount(sum))throw Error("Invalid total");
  counts.set(a.tag,sum);
 }
 return {status,scope:"public-primary-apk-downloads",totalDownloads,counts:[...counts].map(([tag,downloads])=>({tag,downloads})),checkedAt,retainedAssets};
}
export function extractCounts(releases){return summarize(extractAssets(releases),"ok",null).counts}
async function readPages(fetcher){
 const all=[];const signal=AbortSignal.timeout(9500);
 for(let page=1;page<=100;page++){
  const url=new URL(RELEASES);url.searchParams.set("per_page","100");url.searchParams.set("page",String(page));
  const r=await fetcher(url.href,{headers:{Accept:"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"Ward-Planner-APK-Count"},redirect:"error",signal});
  if(!r.ok)throw Error("GitHub count unavailable");
  const items=await r.json();if(!Array.isArray(items))throw Error("Invalid release page");
  all.push(...items);
  const link=r.headers?.get?.("link")||"";
  const next=link.split(",").map(s=>s.trim()).find(s=>/;\s*rel="next"/.test(s));
  if(next){
   const raw=next.match(/^<([^>]+)>/)?.[1];const u=new URL(raw||"");
   // GitHub's Link can use a numeric /repositories/{id}/releases path.
   // Follow page numbers only, not arbitrary URLs or additional query options.
   if(u.origin!==RELEASES.origin||!([RELEASES.pathname].includes(u.pathname)||/^\/repositories\/\d+\/releases$/.test(u.pathname))||Number(u.searchParams.get("page"))!==page+1||u.searchParams.get("per_page")!=="100")throw Error("Unexpected pagination");
  }else if(items.length<100)return all;
  if(page===100)throw Error("Release paging limit");
 }
 throw Error("Release paging incomplete");
}
export function createReader(fetcher=fetch,now=Date.now,seed=SEED){
 const initial=seed.assets.map(a=>({...a}));let assets=initial,cached=null,failed=-Infinity,inflight=null;
 const stale=()=>cached?{...cached.value,status:"stale"}:initial.length?summarize(initial,"stale",seed.checkedAt,initial.length):{status:"unavailable",scope:"public-primary-apk-downloads",totalDownloads:null,counts:[]};
 return async function read(){
  if(cached&&now()-cached.at<FRESH)return cached.value;
  if(now()-failed<RETRY)return stale();
  if(inflight)return inflight;
  inflight=(async()=>{
   try{
    const fresh=extractAssets(await readPages(fetcher));
    if(!fresh.length)throw Error("No eligible public assets");
    // Treat an asset recreated under the exact same release tag/name as the
    // same logical download endpoint. We cannot know whether a replacement
    // copied the old counter, so keep the highest verified value, never sum it.
    const role=a=>a.tag+"\u001f"+a.name;
    const byId=new Map(fresh.map(a=>[a.id,a]));const merged=new Map();let retained=0;
    for(const a of fresh){
     const b=merged.get(role(a));
     if(!b||a.downloads>b.downloads)merged.set(role(a),a);
    }
    for(const a of assets){
     const sameId=byId.get(a.id),b=merged.get(role(a));
     if(sameId&&(sameId.name!==a.name||sameId.tag!==a.tag))throw Error("Conflicting asset identity");
     if(!b||b.downloads<a.downloads){merged.set(role(a),a);retained++;}
     else if(b.id!==a.id)retained++;
    }
    const next=[...merged.values()];
    const value=summarize(next,retained?"stale":"ok",new Date(now()).toISOString(),retained);
    assets=next;cached={at:now(),value};return value;
   }catch{
    failed=now();return stale();
   }finally{inflight=null}
  })();
  return inflight;
 }
}
const read=createReader();
export default async function apkDownloadCount(req,res){
 res.setHeader("Content-Type","application/json; charset=utf-8");
 res.setHeader("X-Content-Type-Options","nosniff");
 if(req.method!=="GET"||new URL(req.url,"https://ward-program-planner.vercel.app").search){
  res.setHeader("Cache-Control","no-store");return res.status(req.method!=="GET"?405:400).end(JSON.stringify({status:"unavailable",scope:"public-primary-apk-downloads",totalDownloads:null,counts:[]}));
 }
 const value=await read();const good=value.status==="ok";
 res.setHeader("Cache-Control",good?"public, max-age=60":"public, max-age=30");
 res.setHeader("Vercel-CDN-Cache-Control",good?"public, s-maxage=600, stale-while-revalidate=1200":"public, s-maxage=60");
 return res.status(200).end(JSON.stringify(value));
}
