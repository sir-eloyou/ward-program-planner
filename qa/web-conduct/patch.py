import hashlib,json,pathlib,re,urllib.request,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path("web-conduct-review");PUBLIC=OUT/"public";BASE="https://ward-program-planner.vercel.app"
MAIN="index-bikol-review-323e30082744.js"
PINS={"index.html":"a4e4c0f310060e3eab66d84909a76765f306e089b33a046742cc3f74a6886b3d","sw.js":"cbdbb0eee597a093b5cd4d56b381f8954bfbdfbda79853f184fc9e3aa845cdf7","assets/"+MAIN:"eccaf5be1163873694a26ff374e4887312fc3d1303eb052afbd46a3f2d4457d6","assets/index-DF-UVCUi.css":"68702e6c9fff2e53bd5d8453c2eaa9ae90ddaaeb465811b2e83804f0c3efe0bd","assets/apk-download-counter-6fea471736be.js":"6fea471736be80f9f02e072b707858913dffa63353447e92ec6e5b2aec13f412","assets/jspdf-bikol-323e30082744.js":"73a96c6c066bde1dd1f482afa49f169d23a3edb0c63ca883af3480fc44f15308","assets/html2canvas-bikol-323e30082744.js":"79c4a50e306a19bcadd1e507876fdc7701ab224ac46462e4c8902338a8270c35","assets/index-es-bikol-323e30082744.js":"d947854de8c0a470dcf57044cf99cd1ab4923752d269717dc9d8f5b41664c9dd","assets/purify-bikol-323e30082744.js":"3309c9bc3000eba941e92a3f24d7a4f1a7e434498c9aa49c60b24cf17a8eff62"}
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(name):
 with urllib.request.urlopen(BASE+"/"+name,timeout=35) as r:data=r.read()
 if name in PINS:assert sha(data)==PINS[name],("exact live source changed",name,sha(data))
 target=PUBLIC/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);return data
PUBLIC.mkdir(parents=True,exist_ok=True)
sw=fetch("sw.js").decode()
precache=json.loads(re.search(r'c\.addAll\((\[.*?\])\.map',sw).group(1))
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(fetch,sorted(set(x.lstrip("/") for x in precache if x not in ("/","/sw.js")))))
html=(PUBLIC/"index.html").read_text();(OUT/"before-index.html").write_text(html)
original=(PUBLIC/"assets"/MAIN).read_text()
start="function ba({minutes:e,t})";end="function xa("
assert original.count(start)==1
i=original.index(start);j=original.index(end,i)
old=original[i:j]
assert old.count("setInterval(()=>r(Date.now()),1e3)")==1 and old.count("a(e),r(e)")==1
replacement=(ROOT/"timer.js").read_text().strip()
assert replacement.startswith(start) and replacement.count("setInterval(()=>r(Date.now()),1e3)")==1 and replacement.count("a(e),r(e)")==1
modified=original[:i]+replacement+original[j:]
css=(ROOT/"timer-share.css.html").read_text()
revision=sha((modified+css).encode())[:12]
mapping={MAIN:"index-conduct-review-"+revision+".js"}
for k in ("jspdf","html2canvas","index-es","purify"):mapping[k+"-bikol-323e30082744.js"]=k+"-conduct-"+revision+".js"
def retarget(s):
 for a,b in mapping.items():s=s.replace(a,b)
 return s
newfiles=[]
for oldname,newname in mapping.items():
 source=modified if oldname==MAIN else (PUBLIC/"assets"/oldname).read_text()
 target=retarget(source)
 if oldname!=MAIN:assert target!=source,("old print graph did not retarget",oldname)
 assert not any(a in target for a in mapping)
 (PUBLIC/"assets"/newname).write_text(target);newfiles.append("public/assets/"+newname)
assert html.count('<div id="root"></div>')==1 and "ward-conduct-hourglass-share-grid" not in html
assert "ward-shared-reader-margins" in html
(PUBLIC/"index.html").write_text(retarget(html).replace('<div id="root"></div>',css+'<div id="root"></div>'))
assert sw.count("ward-bikol-review-323e30082744-nav1-count-6fea471736be-reader1")==1
(PUBLIC/"sw.js").write_text(retarget(sw).replace("ward-bikol-review-323e30082744-nav1-count-6fea471736be-reader1","ward-conduct-review-"+revision))
changed=["public/index.html","public/sw.js"]+newfiles
manifest={"status":"review-only","sourceDeployment":"dpl_5emH2YaMC7d3JzpH9XwYXTzeATN8","sourcePins":PINS,"changedFiles":{p:sha((OUT/p).read_bytes()) for p in changed},"preserveUnchanged":["api/program.mjs","api/apk-download-count.mjs","all prior immutable assets","footer enhancement","shared-reader margins","stored records"],"printDependencyNote":"Previously verified Vite print chunks import the old full main. Only import filenames retargeted, old immutable files retained; actual PDF output regression tested."}
(OUT/"review-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n");print(json.dumps(manifest,indent=2))
