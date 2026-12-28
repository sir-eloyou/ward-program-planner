"""Refuse a release with inconsistent HTML, release marker or offline cache.
Run with the exact staged source root before every Ward Planner web deployment.
Example: python qa/ward-refresh/validate_release.py ./staged-source --previous ward-refresh-20261228-1
"""
import argparse, hashlib, json, pathlib, re
p=argparse.ArgumentParser()
p.add_argument("source_root",type=pathlib.Path)
p.add_argument("--previous",help="Currently deployed website release marker; require a new marker.")
args=p.parse_args()
public=args.source_root/"public"
marker=json.loads((public/"ward-release.json").read_text())
revision=marker.get("revision")
assert isinstance(revision,str) and re.fullmatch(r"ward-[a-z0-9-]{1,80}",revision),"Invalid release marker"
assert revision!=args.previous,"A new product deploy must bump its release marker"
html=(public/"index.html").read_text()
worker=(public/"sw.js").read_text()
assert re.findall(r'<meta name="ward-release" content="([^"]+)">',html)==[revision],"HTML release mismatch"
assert re.findall(r'const version="([^"]+)"',worker)==[revision],"Worker cache version mismatch"
assets=json.loads(re.search(r'const assets=(\[.*?\])\n',worker).group(1))
assert "/" in assets and "/index.html" in assets and "/ward-release.json" not in assets,"Offline shell list mismatch"
assert all((public/x.lstrip("/")).is_file() for x in assets if x!="/"),"Missing precache file"
helper=re.findall(r'<script defer src="(/assets/ward-update-[a-f0-9]{12}\.js)"></script>',html)
assert len(helper)==1 and helper[0] in assets,"Missing update notice in offline shell"
assert hashlib.sha256((public/helper[0].lstrip("/")).read_bytes()).hexdigest()[:12] in helper[0],"Update helper filename hash mismatch"
for asset in re.findall(r'(?:src|href)="(/assets/[^"]+)"',html):
 assert asset in assets,"HTML asset missing from precache: "+asset
headers={r["source"]:r["headers"] for r in json.loads((args.source_root/"vercel.json").read_text())["headers"]}
for route in ["/","/index.html","/sw.js","/ward-release.json"]:
 assert any(h['key'].lower()=='cache-control' and ('no-cache' in h['value'] or 'no-store' in h['value']) for h in headers[route]),"Freshness header missing: "+route
assert "self.skipWaiting()" in worker and "cache:'reload'" in worker and "u.pathname==='/ward-release.json'" in worker,"Freshness lifecycle missing"
print("Release metadata and all precache assets coherent:",revision)
