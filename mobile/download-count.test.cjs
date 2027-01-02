const assert=require("node:assert/strict"),c=require("./download-count.cjs");
const now=Date.parse("2027-01-02T00:00:00Z"),sample={status:"ok",scope:"public-primary-apk-downloads",totalDownloads:439,checkedAt:"2027-01-02T00:00:00Z"};
const releases=[
 {tag_name:"v0.2.23-rn-preview.1",assets:[{name:"Ward-Planner-React-Native.apk",download_count:3},{name:"Ward-Planner-v0.2.23.apk",download_count:1},{name:"SHA256SUMS.txt",download_count:8}]},
 {tag_name:"v0.1.1-preview.2",assets:[{name:"app-arm64-v8a-release.apk",download_count:8},{name:"app-armeabi-v7a-release.apk",download_count:2}]},
 {tag_name:"v0.1.0-preview.1",assets:[{name:"Ward-Program-Planner-test.apk",download_count:3}]},
 {tag_name:"v0.2.22-rn-preview.1",draft:true,assets:[{name:"Ward-Planner-React-Native.apk",download_count:100}]}
];
(async()=>{
 assert.equal(c.parseCount(c.snapshot).status,"stale");
 assert(!c.fresh(c.snapshot,now));
 assert.equal(c.parseCount({...sample,totalDownloads:0}).totalDownloads,0);
 assert.equal(c.parseCount({...sample,totalDownloads:-1}),null);
 assert.equal(c.parseCount({...sample,scope:"unique-installs"}),null);
 assert.equal(c.parseCount({...sample,checkedAt:"bad"}),null);
 assert(c.fresh(sample,now+1000));assert(!c.fresh(sample,now+c.TTL));assert(!c.fresh(sample,now-1));
 assert.equal(c.mergeCount(sample,{...sample,totalDownloads:400}).status,"stale");
 assert.equal(c.mergeCount(sample,{...sample,totalDownloads:400}).totalDownloads,439);
 assert.equal(c.mergeCount(sample,{...sample,totalDownloads:440}).totalDownloads,440);
 assert.equal(c.countPublicReleases(releases,sample.checkedAt).totalDownloads,14);
 assert.throws(()=>c.countPublicReleases([]));
 const ok=await c.fetchCount(async(url,opts)=>{assert.equal(url,c.URL);assert.equal(opts.method,"GET");return {ok:true,text:async()=>JSON.stringify(sample)}});
 assert.equal(ok.totalDownloads,439);
 let calls=[];
 const fallback=await c.fetchCount(async url=>{calls.push(url);return url===c.URL?{ok:false}:{ok:true,text:async()=>JSON.stringify(releases)}});
 assert.equal(fallback.totalDownloads,14);assert.equal(fallback.status,"stale");
 assert.equal(calls.length,2);assert(calls[1].startsWith(c.RELEASES));
 await assert.rejects(c.fetchCount(async()=>({ok:false})));
 const paged=await c.fetchGithubCount(async url=>({ok:true,text:async()=>JSON.stringify(url.endsWith("page=1")?[...releases,...Array.from({length:96},()=>({draft:true}))]:[])}));
 assert.equal(paged.totalDownloads,14);
 console.log("PASS public APK count, fallback, pagination, refresh freshness and failure handling");
})().catch(e=>{console.error(e);process.exitCode=1});
