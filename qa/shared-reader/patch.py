import hashlib,json,pathlib,re,urllib.request,concurrent.futures
OUT=pathlib.Path("shared-reader-review"); PUBLIC=OUT/"public"; BASE="https://ward-program-planner.vercel.app"
PINS={"index.html":"880dece46a529d5c692029cab867bd9342ab0921b30071639e077ce4f0f93e32","sw.js":"8822cfe241023611d4a99645eb4ad1f8e27305df5c01d962da5fb2f8d6745a8f","assets/index-bikol-review-323e30082744.js":"eccaf5be1163873694a26ff374e4887312fc3d1303eb052afbd46a3f2d4457d6","assets/index-DF-UVCUi.css":"68702e6c9fff2e53bd5d8453c2eaa9ae90ddaaeb465811b2e83804f0c3efe0bd","assets/apk-download-counter-6fea471736be.js":"6fea471736be80f9f02e072b707858913dffa63353447e92ec6e5b2aec13f412"}
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(name):
 with urllib.request.urlopen(BASE+"/"+name,timeout=30) as r:data=r.read()
 if name in PINS:assert sha(data)==PINS[name],("exact live source changed",name,sha(data))
 target=PUBLIC/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);return data
PUBLIC.mkdir(parents=True,exist_ok=True)
sw=fetch("sw.js").decode()
precache=json.loads(re.search(r'c\.addAll\((\[.*?\])\.map',sw).group(1))
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(fetch,sorted(set(x.lstrip("/") for x in precache if x not in ("/","/sw.js")))))
html=(PUBLIC/"index.html").read_text();(OUT/"before-index.html").write_text(html)
assert html.count('<div id="root"></div>')==1
main=(PUBLIC/"assets/index-bikol-review-323e30082744.js").read_text()
assert main.count('className:'+chr(96)+'wrap preview'+chr(96))==1
assert 'className:'+chr(96)+'sharedPaper'+chr(96) in main
css="""<style id="ward-shared-reader-margins">
/* Shared-link reader only; print styles and ordinary planner remain untouched. */
@media screen and (max-width:800px){
 #root > main.wrap.preview:has(> article.sharedPaper){
  width:calc(100% - 28px);max-width:760px;margin-inline:auto;box-sizing:border-box;
 }
 #root > main.wrap.preview:has(> article.sharedPaper) > .bar.heading.controls{
  display:flex;align-items:center;justify-content:space-between;flex-wrap:nowrap;gap:10px;
 }
 #root > main.wrap.preview:has(> article.sharedPaper) > .bar.heading.controls > span{
  flex:1 1 auto;min-width:0;overflow-wrap:anywhere;
 }
 #root > main.wrap.preview:has(> article.sharedPaper) > .bar.heading.controls > button.primary{
  flex:0 0 auto;min-height:44px;
 }
 #root > main.wrap.preview > article.sharedPaper{
  width:100%;max-width:100%;min-width:0;box-sizing:border-box;margin-inline:0;
 }
}
</style>
"""
assert "ward-shared-reader-margins" not in html
(PUBLIC/"index.html").write_text(html.replace('<div id="root"></div>',css+'<div id="root"></div>'))
assert sw.count("ward-bikol-review-323e30082744-nav1-count-6fea471736be")==1
(PUBLIC/"sw.js").write_text(sw.replace("ward-bikol-review-323e30082744-nav1-count-6fea471736be","ward-bikol-review-323e30082744-nav1-count-6fea471736be-reader1"))
changed=["public/index.html","public/sw.js"]
manifest={"status":"review-only","sourceDeployment":"dpl_Do671eTd3iDqEj85k4QpPvuRiErc","sourcePins":PINS,"changedFiles":{p:sha((OUT/p).read_bytes()) for p in changed},"preserveUnchanged":["api/program.mjs","api/apk-download-count.mjs","all original static assets","footer enhancement","user data"]}
(OUT/"review-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n");print(json.dumps(manifest,indent=2))
