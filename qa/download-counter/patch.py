import json,re,hashlib,pathlib,urllib.request,shutil,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path("download-counter-review")
PUBLIC=OUT/"public"
BASE="https://ward-program-planner.vercel.app"
OLD="assets/apk-download-counter-8d66f1e03a21.js"
EXPECTED={"index.html":"5ae1602d85140b8cda72a900ebfb39a4126256443f60a0ee84dbae4690a0d0f9","sw.js":"763a8370d7b422fa690df65ee2e1b015fda7d35c5cb6706e07ff1b94bc7632e9",OLD:"8d66f1e03a21a90c4b92b56cc9900c19c6452451a56ccc6878c7f3f27dc3576d","assets/index-bikol-review-323e30082744.js":"eccaf5be1163873694a26ff374e4887312fc3d1303eb052afbd46a3f2d4457d6"}
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(path):
 with urllib.request.urlopen(BASE+"/"+path,timeout=30) as r:raw=r.read()
 if path in EXPECTED:assert sha(raw)==EXPECTED[path],("original website changed",path,sha(raw))
 target=PUBLIC/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 return raw
PUBLIC.mkdir(parents=True,exist_ok=True)
sw=fetch("sw.js").decode()
precache=json.loads(re.search(r'c\.addAll\((\[.*?\])\.map',sw).group(1))
files=sorted(set(x.lstrip("/") for x in precache if x!="/"))
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(fetch,[x for x in files if x!="sw.js"]))
html=(PUBLIC/"index.html").read_text()
main=(PUBLIC/"assets/index-bikol-review-323e30082744.js").read_text()
assert main.count("https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.4-rn-preview.1/Ward-Planner-React-Native.apk")==1
assert html.count(OLD)==1 and sw.count("/"+OLD)==1
(OUT/"before-index.html").write_text(html)
oldTag='<script defer src="/'+OLD+'"></script>\n'
original=html.replace(oldTag,"")
assert sha(original.encode())=="e8a4ee67d1130106df3f1efaf4371a1ec52507eed1e5404a5e59bc66d2cb166d"
(OUT/"original-index.html").write_text(original)
client=(ROOT/"counter.js").read_bytes()
name="assets/apk-download-counter-"+sha(client)[:12]+".js"
(PUBLIC/name).write_bytes(client)
# Retain identical original main/PDF assets, replace just the old enhancement.
(PUBLIC/"index.html").write_text(html.replace(OLD,name))
assert sw.count("ward-bikol-review-323e30082744-nav1-count-8d66f1e03a21")==1
sw=sw.replace("ward-bikol-review-323e30082744-nav1-count-8d66f1e03a21","ward-bikol-review-323e30082744-nav1-count-"+sha(client)[:12])
sw=sw.replace("/"+OLD,"/"+name)
(PUBLIC/"sw.js").write_text(sw)
# Exact API remains untouched in deployment; copy locally solely for QA.
(OUT/"api").mkdir(exist_ok=True);shutil.copyfile(ROOT/"apk-download-count.mjs",OUT/"api/apk-download-count.mjs")
assert sha((OUT/"api/apk-download-count.mjs").read_bytes())=="7cd31d9c6fc7e1f382f2bf4b2e6fffce4a7df61d81814795c03f80a35c02aa16"
changed=["public/index.html","public/sw.js","public/"+name]
manifest={"status":"review-only","sourceDeployment":"dpl_G7VQPbXu8qJNtNhf7ejQXbXKPS5x","sourcePins":EXPECTED,"changedFiles":{x:sha((OUT/x).read_bytes()) for x in changed},"preserveUnchanged":["api/apk-download-count.mjs","api/program.mjs",OLD,"all original Bikol and print assets"]}
(OUT/"review-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(json.dumps(manifest,indent=2))
