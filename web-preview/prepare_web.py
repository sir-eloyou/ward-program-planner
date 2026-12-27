"""Recover the untouched public production bundle and assets into a test checkout."""
from pathlib import Path
from urllib.request import urlopen, Request
import json, re, hashlib, concurrent.futures
URL='https://ward-program-planner.vercel.app'
expected='998d071d798b69c6d829a59a56813b92f94c2e3f8999e5e3b6b0c93f2ac9f5b8'
root=Path('public');root.mkdir(exist_ok=True);baseline=Path('baseline');baseline.mkdir(exist_ok=True)
def download(path):
 with urlopen(Request(URL+path,headers={'User-Agent':'WardProgramPlanner CI verification'}),timeout=40) as response: return response.read()
sw=(baseline/'sw.js').read_bytes()
paths=json.loads(re.search(rb'addAll\((\[.*?\])\)',sw).group(1))
def copy(p):
 if p=='/':return
 out=root/p[1:];out.parent.mkdir(exist_ok=True,parents=True)
 captured=baseline/out.name
 data=captured.read_bytes() if captured.is_file() else download(p)
 out.write_bytes(data)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(copy,paths))
js=root/'assets/index-3JL4o8XR.js'
assert hashlib.sha256(js.read_bytes()).hexdigest()==expected,'Live base changed; stop and use captured source'
(root/'sw.js').write_bytes(sw)
