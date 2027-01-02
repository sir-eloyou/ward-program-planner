const assert=require("node:assert/strict"),c=require("./download-count.cjs");
const now=Date.parse("2027-01-02T00:00:00Z"),sample={status:"ok",scope:"public-primary-apk-downloads",totalDownloads:429,checkedAt:"2027-01-02T00:00:00Z"};
(async()=>{
 assert.equal(c.parseCount({...sample,totalDownloads:-1}),null);
 assert.equal(c.parseCount({...sample,scope:"unique-installs"}),null);
 assert.equal(c.parseCount({...sample,checkedAt:"bad"}),null);
 assert(c.fresh(sample,now+1000));assert(!c.fresh(sample,now+c.TTL));assert(!c.fresh(sample,now-1));
 assert.equal(c.mergeCount(sample,{...sample,totalDownloads:400}).status,"stale");
 assert.equal(c.mergeCount(sample,{...sample,totalDownloads:400}).totalDownloads,429);
 assert.equal(c.mergeCount(sample,{...sample,totalDownloads:430}).totalDownloads,430);
 const result=await c.fetchCount(async(url,opts)=>{assert.equal(url,c.URL);assert.equal(opts.method,"GET");return {ok:true,text:async()=>JSON.stringify(sample)}});
 assert.equal(result.totalDownloads,429);
 await assert.rejects(c.fetchCount(async()=>({ok:false})));
 console.log("PASS public APK count validation, persistence merge, freshness and failures");
})().catch(e=>{console.error(e);process.exitCode=1});
