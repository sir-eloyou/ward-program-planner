from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
ROOT=Path.cwd();OUT=ROOT/'ward-central-bikol-review';PUBLIC=OUT/'public'
prev=json.loads((OUT/'mobile-nav-review-manifest.json').read_text())
assert prev['revision']=='2f6b5ad5eab7'
sha1=lambda p:hashlib.sha1(p.read_bytes()).hexdigest()
sha256=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tag='v0.2.8-rn-preview.1'
expected_sha='a8505e16cbfc2453789a8220156eec7ac9063b83aa929cec55fb87d9240b21f5'
url='https://github.com/sir-eloyou/ward-program-planner/releases/download/'+tag+'/Ward-Planner-React-Native.apk'
release=json.loads((ROOT/'ward-v028-release.json').read_text())
assert release['tag_name']==tag and not release['draft'] and release['id']==500244489
apk=next(a for a in release['assets'] if a['name']=='Ward-Planner-React-Native.apk')
assert apk['browser_download_url']==url and apk['id']==955652371 and apk['size']==66933393
actual=ROOT/'Ward-Planner-React-Native-v028.apk'
assert sha256(actual)==expected_sha and actual.stat().st_size==apk['size']
old_counter=PUBLIC/'assets/apk-download-counter-e056e1dfc447.js'
assert sha1(old_counter)=='93f7a1b87b3668acffc8c2ba5a63f9baf0536130'
assert sha1(PUBLIC/'index.html')=='68c6b5af47f3f79033604735c7f56abbe80b77e1'
assert sha1(PUBLIC/'sw.js')=='a50a42422f3ca3c031318f26fbe8b344636693d7'
assert sha1(PUBLIC/'assets/index-bikol-nav-2f6b5ad5eab7.js')=='9f44e35ff20fad4d4bff6eb95cad0afc39e66873'
(OUT/'before-index.html').write_bytes((PUBLIC/'index.html').read_bytes())
(OUT/'before-sw.js').write_bytes((PUBLIC/'sw.js').read_bytes())
s=old_counter.read_text()
def one(src,a,b):
 assert src.count(a)==1,(a,src.count(a))
 return src.replace(a,b)
s=one(s,'const priorTags=["v0.2.6-rn-preview.1","v0.2.5-rn-preview.1","v0.2.4-rn-preview.1"],publishedTag="v0.2.7-rn-preview.1",publishedBytes=66922713;',f'const priorTags=["v0.2.7-rn-preview.1","v0.2.6-rn-preview.1","v0.2.5-rn-preview.1","v0.2.4-rn-preview.1"],publishedTag="{tag}",publishedBytes={apk["size"]};')
digest=hashlib.sha256(s.encode()).hexdigest()[:12]
new_counter=PUBLIC/'assets'/f'apk-download-counter-{digest}.js'
new_counter.write_text(s)
old_name=old_counter.name
html=one((PUBLIC/'index.html').read_text(),old_name,new_counter.name)
(PUBLIC/'index.html').write_text(html)
sw=one((PUBLIC/'sw.js').read_text(),old_name,new_counter.name)
sw=one(sw,'ward-bikol-nav-2f6b5ad5eab7',f'ward-bikol-nav-download-{digest}')
(PUBLIC/'sw.js').write_text(sw)
assert old_counter.exists() and sha1(PUBLIC/'assets/index-bikol-nav-2f6b5ad5eab7.js')=='9f44e35ff20fad4d4bff6eb95cad0afc39e66873'
files=[PUBLIC/'index.html',PUBLIC/'sw.js',new_counter]
manifest={'scope':'Exact link-only change; overlay on 67 source files of dpl_FBV8eZFSNGKhPCCHdvGvNmfPZ9ZD. Keep all old immutable assets and untouched source files. Do not deploy manifest.',
 'baseDeployment':'dpl_FBV8eZFSNGKhPCCHdvGvNmfPZ9ZD',
 'release':{'tag':tag,'assetId':apk['id'],'releaseId':release['id'],'bytes':apk['size'],'sha256':expected_sha,'url':url},
 'unchanged':{'mainBundle':'9f44e35ff20fad4d4bff6eb95cad0afc39e66873','counterApi':'6f462fe8b4d3ebe4a1bfa609262903842264be5d','sharingApi':'20083a31b38149521e25ae08832808a01f85c557'},
 'changes':[{'path':'public/'+str(p.relative_to(PUBLIC)),'sha1':sha1(p),'sha256':sha256(p),'bytes':p.stat().st_size} for p in files],
 'cacheVersion':f'ward-bikol-nav-download-{digest}','newCounter':new_counter.name,'oldCounterRetained':old_name,
 'olderDownloadRow':'Hidden entirely; releases remain on GitHub.'}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
with ZipFile(ROOT/'ward-v028-link-only-patch.zip','w',ZIP_DEFLATED) as z:
 for p in files:z.write(p,'public/'+str(p.relative_to(PUBLIC)))
 z.write(OUT/'manifest.json','manifest.json')
print(json.dumps(manifest,indent=2))
