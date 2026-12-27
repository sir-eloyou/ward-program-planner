import json,re,hashlib,pathlib,urllib.request,shutil,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path("download-counter-review")
PUBLIC=OUT/"public"
BASE="https://ward-program-planner.vercel.app"
OLD="assets/apk-download-counter-72851935f253.js"
EXPECTED={"index.html":"296ef73c2b08b3fb728b1191a247221593bd15c5699616f22f0aa11ea03026bb","sw.js":"cd0cdf84082814e5e361032d3a45f0ede08919fe648b867c6e4545ae066155ac",OLD:"72851935f253801b159e08c376a45ea0210a928b773a7014fc3e1c6d6b6a76de","assets/index-bikol-review-323e30082744.js":"eccaf5be1163873694a26ff374e4887312fc3d1303eb052afbd46a3f2d4457d6"}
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
# A new link can only exist once GitHub publishes the exact verified APK.
TAG="v0.2.5-rn-preview.1"
APK_SHA="2b2e91ce33378a59175cf7417a9bef445300b75a7886037971f60695ff54e495"
request=urllib.request.Request("https://api.github.com/repos/sir-eloyou/ward-program-planner/releases/tags/"+TAG,headers={"Accept":"application/vnd.github+json","User-Agent":"Ward-Planner-release-link-verification"})
with urllib.request.urlopen(request,timeout=30) as r:release=json.load(r)
assert release["tag_name"]==TAG and not release["draft"] and release["prerelease"]
asset=next(x for x in release["assets"] if x["name"]=="Ward-Planner-React-Native.apk")
assert asset["state"]=="uploaded" and asset["digest"]=="sha256:"+APK_SHA and asset["size"]>0
assert asset["browser_download_url"]=="https://github.com/sir-eloyou/ward-program-planner/releases/download/"+TAG+"/Ward-Planner-React-Native.apk"
(OUT/"verified-release.json").write_text(json.dumps({"tag":TAG,"bytes":asset["size"],"digest":asset["digest"],"url":asset["browser_download_url"],"observedDownloads":asset["download_count"]},indent=2)+"\n")
template=(ROOT/"counter.js").read_text()
assert template.count("__APK_BYTES__")==1
client=template.replace("__APK_BYTES__",str(asset["size"])).encode()
name="assets/apk-download-counter-"+sha(client)[:12]+".js"
(PUBLIC/name).write_bytes(client)
# Retain identical original main/PDF assets, replace just the old enhancement.
(PUBLIC/"index.html").write_text(html.replace(OLD,name))
assert sw.count("ward-bikol-review-323e30082744-nav1-count-72851935f253")==1
sw=sw.replace("ward-bikol-review-323e30082744-nav1-count-72851935f253","ward-bikol-review-323e30082744-nav1-count-"+sha(client)[:12])
sw=sw.replace("/"+OLD,"/"+name)
(PUBLIC/"sw.js").write_text(sw)
# Exact API remains untouched in deployment; copy locally solely for QA.
(OUT/"api").mkdir(exist_ok=True);shutil.copyfile(ROOT/"apk-download-count.mjs",OUT/"api/apk-download-count.mjs")
assert sha((OUT/"api/apk-download-count.mjs").read_bytes())=="7cd31d9c6fc7e1f382f2bf4b2e6fffce4a7df61d81814795c03f80a35c02aa16"
changed=["public/index.html","public/sw.js","public/"+name]
manifest={"status":"review-only","sourceDeployment":"dpl_DcS3A9pALhFHVVYQhyMbhtChWp6V","sourcePins":EXPECTED,"changedFiles":{x:sha((OUT/x).read_bytes()) for x in changed},"preserveUnchanged":["api/apk-download-count.mjs","api/program.mjs",OLD,"all original Bikol and print assets"]}
(OUT/"review-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(json.dumps(manifest,indent=2))
