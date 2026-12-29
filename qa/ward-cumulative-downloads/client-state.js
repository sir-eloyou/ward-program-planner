const snapshot={status:"stale",totalDownloads:__BASELINE_TOTAL__,checkedAt:__BASELINE_TIME__};
 const cacheKey="ward-apk-cumulative-downloads-v1";
 const validTotal=n=>Number.isSafeInteger(n)&&n>=0;
 let result=snapshot,requested=false,fetching=false;
 try{
  const stored=JSON.parse(localStorage.getItem(cacheKey)||"null");
  if(stored&&validTotal(stored.totalDownloads)&&stored.totalDownloads>=snapshot.totalDownloads&&typeof stored.checkedAt==="string"&&Number.isFinite(Date.parse(stored.checkedAt)))result={...stored,status:"stale"};
 }catch{}
 function remember(data){
  if(!data||!["ok","stale"].includes(data.status)||data.scope!=="public-primary-apk-downloads"||!validTotal(data.totalDownloads)||typeof data.checkedAt!=="string"||!Number.isFinite(Date.parse(data.checkedAt))){result={...result,status:"stale"};return}
  if(data.totalDownloads<result.totalDownloads){result={...result,status:"stale"};return}
  result={status:data.status,totalDownloads:data.totalDownloads,checkedAt:data.checkedAt};
  try{localStorage.setItem(cacheKey,JSON.stringify(result))}catch{}
 }
 function requestCount(){
  if(fetching)return;fetching=true;
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),14000);
  fetch("/api/apk-download-count",{credentials:"omit",signal:controller.signal}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{remember(data);render()}).catch(()=>{result={...result,status:"stale"};render()}).finally(()=>{clearTimeout(timer);fetching=false});
 }
