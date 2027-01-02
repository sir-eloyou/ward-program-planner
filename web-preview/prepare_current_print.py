"""Rebuild the reviewed live web snapshot, then add print-only vector frames.

Refuses changed production HTML, service worker or asset bytes. This is a
preview build, not a deployment. Re-pin only after reviewing a new release.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,re,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE/'public'
BASE='https://ward-program-planner.vercel.app'
HASH=lambda b:hashlib.sha256(b).hexdigest()
INDEX='e7712cff5489fb89ee80ee73b1ccd5727a83d10518a619ffe4c24875a4417283'
SW='d8cb9b5da57737c7b492c5850857af38049b932d4e5a0c87431b4918c25f6d58'
def fetch(path):
 if not path.startswith('/') or path.startswith('//') or '..' in path:raise ValueError(path)
 with urlopen(Request(BASE+path,headers={'User-Agent':'WardPlanner-Review/1'}),timeout=45) as response:return response.read()
def main():
 index,sw=fetch('/'),fetch('/sw.js')
 if HASH(index)!=INDEX or HASH(sw)!=SW:raise RuntimeError('Live snapshot changed; review and re-pin before building')
 paths=json.loads(re.search(rb'const assets=(\[.*?\])',sw).group(1))
 manifest=json.loads((HERE/'print-snapshot-hashes.json').read_text())
 def save(path):
  if path in ('/','/index.html'):return
  data=fetch(path)
  if HASH(data)!=manifest.get(path):raise RuntimeError('Asset changed: '+path)
  out=ROOT/path.lstrip('/');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
 with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(save,paths))
 ROOT.mkdir(parents=True,exist_ok=True)
 js='/assets/ward-print-vector-v2.js';css='/assets/ward-print-vector-v2.css'
 (ROOT/js.lstrip('/')).write_bytes((HERE/'print-frame-overlay.js').read_bytes())
 (ROOT/css.lstrip('/')).write_bytes((HERE/'print-frame-overlay.css').read_bytes())
 iconjs='/assets/ward-compact-icon-actions.js';iconcss='/assets/ward-compact-icon-actions.css'
 (ROOT/iconjs.lstrip('/')).write_bytes((HERE/'compact-icon-actions.js').read_bytes())
 (ROOT/iconcss.lstrip('/')).write_bytes((HERE/'compact-icon-actions.css').read_bytes())
 html=index.decode().replace('</html>','<link rel="stylesheet" href="'+css+'"><script defer src="'+js+'"></script><link rel="stylesheet" href="'+iconcss+'"><script defer src="'+iconjs+'"></script>\n</html>')
 (ROOT/'index.html').write_text(html)
 swtext=sw.decode().replace('const version="','const version="print-vector-v2-')
 swtext=swtext.replace('const assets=[','const assets=["'+js+'","'+css+'","'+iconjs+'","'+iconcss+'",',1)
 (ROOT/'sw.js').write_text(swtext)
 print('Prepared reviewed web snapshot with print-only SVG frames')
if __name__=='__main__':main()
