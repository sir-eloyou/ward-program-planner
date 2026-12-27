import json,re,hashlib,pathlib,urllib.request,shutil,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path("download-counter-review")
PUBLIC=OUT/"public"
BASE="https://ward-program-planner.vercel.app"
EXPECTED={"index.html":"e8a4ee67d1130106df3f1efaf4371a1ec52507eed1e5404a5e59bc66d2cb166d","sw.js":"1e5cf4d808d95548db0932719af962786b743612e4abcb3e11a81e817cd658fa","assets/index-bikol-review-323e30082744.js":"eccaf5be1163873694a26ff374e4887312fc3d1303eb052afbd46a3f2d4457d6"}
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
assert html.count("</html>")==1
client=(ROOT/"counter.js").read_bytes()
name="assets/apk-download-counter-"+sha(client)[:12]+".js"
(PUBLIC/name).write_bytes(client)
# Deferred independent enhancement: do not touch the main React or print modules.
html=html.replace("</html>",'<script defer src="/'+name+'"></script>\n</html>')
(PUBLIC/"index.html").write_text(html)
# Preserve app shell and add only the immutable enhancement script to precache.
assert sw.count("ward-bikol-review-323e30082744-nav1")==1
sw=sw.replace("ward-bikol-review-323e30082744-nav1","ward-bikol-review-323e30082744-nav1-count-"+sha(client)[:12])
literal=json.dumps(precache,separators=(",",":"))
assert literal in sw
sw=sw.replace(literal,json.dumps(precache+["/"+name],separators=(",",":")))
(PUBLIC/"sw.js").write_text(sw)
(OUT/"api").mkdir(exist_ok=True);shutil.copyfile(ROOT/"apk-download-count.mjs",OUT/"api/apk-download-count.mjs")
changed=["public/index.html","public/sw.js","public/"+name,"api/apk-download-count.mjs"]
manifest={"status":"review-only","sourceDeployment":"dpl_EfKkZbSQmBFAckrAEAWcjZ7oxsoJ","sourcePins":EXPECTED,"changedFiles":{x:sha((OUT/x).read_bytes()) for x in changed}}
(OUT/"review-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(json.dumps(manifest,indent=2))
