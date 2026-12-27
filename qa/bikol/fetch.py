import urllib.request, pathlib, re, hashlib, concurrent.futures
base="https://ward-program-planner.vercel.app"
src=pathlib.Path("bikol-input");src.mkdir(exist_ok=True)
out=pathlib.Path("bikol-output");out.mkdir(exist_ok=True)
pins={"index.html":"c8d65b4a2b522c50f0d15595f953cb194d0b84aa14d79402ea42662eae2f81b5","sw.js":"1ea74d1154cb35ddeef14c312fa3a2da7cde31b673504af77287f4df671e6a90","app.js":"73ce97693e99c63fa3261d6832152bf65050ed693de4a5c7d72fb89b2b96afa7"}
paths={"index.html":"/index.html","sw.js":"/sw.js","app.js":"/assets/index-rn-download-73ce97693e99.js"}
for name,route in paths.items():
 with urllib.request.urlopen(base+route,timeout=30) as r:data=r.read()
 assert hashlib.sha256(data).hexdigest()==pins[name],f"Exact reviewed live source changed: {name}"
 (src/name).write_bytes(data)
assets=re.findall(r'"(/[^"]+)"',(src/'sw.js').read_text())
# The unchanged jsPDF/html2canvas/purify split chunks import this original
# Vite main chunk for shared runtime exports. It remains on production but
# is no longer in the newer service-worker precache list.
assets.append("/assets/index-3JL4o8XR.js")
def get(route):
 if route in paths.values():return
 file=out/route.lstrip("/")
 file.parent.mkdir(parents=True,exist_ok=True)
 with urllib.request.urlopen(base+route,timeout=30) as r:data=r.read()
 assert data,f"Empty asset {route}"
 file.write_bytes(data)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:list(executor.map(get,assets))
print("Fetched exact current website and original public assets; no user data")
