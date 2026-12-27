"""Prepare exact production-to-review PWA assets; never deploy."""
import pathlib,hashlib,re,json,urllib.request,shutil
root=pathlib.Path('pwa-qa');old=root/'old';new=root/'new';old.mkdir(parents=True,exist_ok=True)
origin='https://ward-program-planner.vercel.app'
def get(path):
 assert path.startswith('/') and '..' not in path
 dest=old/path.lstrip('/')
 if path=='/':dest=old/'index.html'
 if dest.exists():return dest
 dest.parent.mkdir(parents=True,exist_ok=True)
 with urllib.request.urlopen(origin+path,timeout=30) as resp:dest.write_bytes(resp.read())
 return dest
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
sw=get('/sw.js');assert sha(sw)=='3f9b30cb766330f32ae18d2ab0dbfcf8da43f5a4ce335d1618ca1be5e73de1e5'
s=sw.read_text();m=re.search(r'c\.addAll\((\[.*?\])\)',s)
assert m,'Expected original precache list not found'
paths=json.loads(m.group(1))
for item in paths:get(item)
assert sha(old/'index.html')=='fcd024ba570db14d8b21f848dd1a2c979ebb11499ac9fd52bbd01ad15c2f13d0'
assert sha(old/'assets/index-rn-download-3ffe56383d5e.js')=='3ffe56383d5efa0855ddd7e339d3cb306cb492bb30d7c1b38db4030d97391814'
assert sha(old/'church-symbol.png')=='f0d29b29c060f0fa8fbe509428a955652e6bdd4350588fe486b4bf9986c10e58'
review=pathlib.Path('web-checked/new')
index=review/'index.html';script=review/'assets/index-hymn-edition-43b2ffdf4036.js'
assert sha(index)=='1109295ce7fafee299aa79b6f57f1e654abf0fdbe2eaf6be7ca18fbd54632467'
assert sha(script)=='43b2ffdf4036ba760ebbd82fa1713e543376578d6c0220f08faf26b7e5456fa2'
shutil.copytree(old,new,dirs_exist_ok=True)
shutil.copy2(index,new/'index.html')
shutil.copy2(script,new/'assets'/script.name)
assert s.count('ward-rn-download-3ffe56383d5e')==1 and s.count('/assets/index-rn-download-3ffe56383d5e.js')==1
version='ward-hymn-layout-'+sha(index)[:12]
s=s.replace('ward-rn-download-3ffe56383d5e',version).replace('/assets/index-rn-download-3ffe56383d5e.js','/assets/'+script.name)
(new/'sw.js').write_text(s)
# Only staged three-file map is deployable; old asset must remain available.
deploy=root/'deploy-map';(deploy/'assets').mkdir(parents=True,exist_ok=True)
for item in ['index.html','sw.js','assets/'+script.name]:shutil.copy2(new/item,deploy/item)
manifest={x:sha(deploy/x) for x in ['index.html','sw.js','assets/'+script.name]}
(root/'deploy-sha256.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
