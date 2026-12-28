from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,urllib.request
root=Path.cwd()
workspace=root/'ward-v026-download-link-only'
base=workspace/'public'
sha1=lambda p:hashlib.sha1(p.read_bytes()).hexdigest()
sha256=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tag='v0.2.7-rn-preview.1'
expected_sha='6b8821aa6c297dc94493646cf4c6af9004014ab922dfd49851ff6243b9c1e840'
url='https://github.com/sir-eloyou/ward-program-planner/releases/download/'+tag+'/Ward-Planner-React-Native.apk'
release=json.loads((root/'ward-v027-release.json').read_text())
assert release['tag_name']==tag and not release['draft']
apk=next(a for a in release['assets'] if a['name']=='Ward-Planner-React-Native.apk')
assert apk['browser_download_url']==url and apk['id']==955308973 and apk['size']==66922713 and release['id']==500177806
actual=root/'Ward-Planner-React-Native.apk'
assert sha256(actual)==expected_sha and actual.stat().st_size==apk['size']
old_counter=base/'assets/apk-download-counter-0712c9b79477.js'
assert sha1(old_counter)=='bb383055f4d6bcae9d1ad255a8f6ad4dd4ffd929'
assert sha1(base/'index.html')=='a4460e25260a0453ceae2566e14e3952f58b7c04'
assert sha1(base/'sw.js')=='aeacf4bf176e0da5b4abbbe59190a70df11bb385'
assert sha1(base/'assets/index-conduct-review-5bd64115a652.js')=='60f09a37eda7c1062b128cdb2bbe37078369472c'
(workspace/'before-index.html').write_bytes((base/'index.html').read_bytes())
(workspace/'before-sw.js').write_bytes((base/'sw.js').read_bytes())
s=old_counter.read_text()
def one(src,a,b):
 assert src.count(a)==1,(a,src.count(a))
 return src.replace(a,b)
s=one(s,'const priorTag="v0.2.5-rn-preview.1",legacyPrimaryTag="v0.2.4-rn-preview.1",publishedTag="v0.2.6-rn-preview.1",publishedBytes=65746408;',f'const priorTags=["v0.2.6-rn-preview.1","v0.2.5-rn-preview.1","v0.2.4-rn-preview.1"],publishedTag="{tag}",publishedBytes={apk["size"]};')
s=one(s,'if(pieces[0]===priorTag||pieces[0]===legacyPrimaryTag){','if(priorTags.includes(pieces[0])){')
s=one(s,'[releasePrefix+priorTag,releasePrefix+legacyPrimaryTag].includes(release.href)','priorTags.some(previous=>releasePrefix+previous===release.href)')
digest=hashlib.sha256(s.encode()).hexdigest()[:12]
new_counter=base/'assets'/f'apk-download-counter-{digest}.js'
new_counter.write_text(s)
old_name=old_counter.name
html=one((base/'index.html').read_text(),old_name,new_counter.name)
(base/'index.html').write_text(html)
sw=one((base/'sw.js').read_text(),old_name,new_counter.name)
sw=one(sw,'ward-conduct-download-0712c9b79477',f'ward-conduct-download-{digest}')
(base/'sw.js').write_text(sw)
assert old_counter.exists() and sha1(base/'assets/index-conduct-review-5bd64115a652.js')=='60f09a37eda7c1062b128cdb2bbe37078369472c'
files=[base/'index.html',base/'sw.js',new_counter]
manifest={'scope':'Link-only change: overlay on exact 46 source files of dpl_3wsf7vXDA1r84JqX5U15gepTXyvc. Keep all old immutable assets and untouched source files. Do not deploy manifest.',
 'baseDeployment':'dpl_3wsf7vXDA1r84JqX5U15gepTXyvc',
 'release':{'tag':tag,'assetId':apk['id'],'releaseId':release['id'],'bytes':apk['size'],'sha256':expected_sha,'url':url},
 'unchanged':{'mainBundle':'60f09a37eda7c1062b128cdb2bbe37078369472c','counterApi':'6f462fe8b4d3ebe4a1bfa609262903842264be5d','sharingApi':'20083a31b38149521e25ae08832808a01f85c557'},
 'changes':[{'path':'public/'+str(p.relative_to(base)),'sha1':sha1(p),'sha256':sha256(p),'bytes':p.stat().st_size} for p in files],
 'cacheVersion':f'ward-conduct-download-{digest}','newCounter':new_counter.name,'oldCounterRetained':old_name,
 'olderDownloadRow':'Hidden entirely; releases remain on GitHub.'}
(workspace/'manifest.json').write_text(json.dumps(manifest,indent=2))
with ZipFile(root/'ward-v027-link-only-patch.zip','w',ZIP_DEFLATED) as z:
 for p in files:z.write(p,'public/'+str(p.relative_to(base)))
 z.write(workspace/'manifest.json','manifest.json')
print(json.dumps(manifest,indent=2))
