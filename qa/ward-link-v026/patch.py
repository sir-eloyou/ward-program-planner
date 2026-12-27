from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,shutil
root=Path.cwd()
archive=root/'ward-web-conduct-share-final.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='afbdbb310c5d0ec7636a731543c8102aa3616ce629d00ebd5a7a0ebaa9122746'
workspace=root/'ward-v026-download-link-only'
base=workspace/'public'
if workspace.exists():shutil.rmtree(workspace)
base.mkdir(parents=True)
with ZipFile(archive) as z:
 for member in z.namelist():
  if member.startswith('web-conduct-review/public/') and not member.endswith('/'):
   dest=base/member.removeprefix('web-conduct-review/public/')
   dest.parent.mkdir(parents=True,exist_ok=True)
   dest.write_bytes(z.read(member))
sha1=lambda p:hashlib.sha1(p.read_bytes()).hexdigest()
sha256=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old_counter=base/'assets/apk-download-counter-6fea471736be.js'
assert sha1(old_counter)=='f6a7ff24ec8a62c39e3ee4365295de984d28548c'
assert sha1(base/'index.html')=='601c92546b6dd89c025590c6403fc0d7a82a6253'
assert sha1(base/'sw.js')=='9de77e83588f074c96b6b0a8f1abf141cdca8547'
assert sha1(base/'assets/index-conduct-review-5bd64115a652.js')=='60f09a37eda7c1062b128cdb2bbe37078369472c'
(workspace/'before-index.html').write_bytes((base/'index.html').read_bytes())
(workspace/'before-sw.js').write_bytes((base/'sw.js').read_bytes())
s=old_counter.read_text()
def one(src,a,b):
 assert src.count(a)==1,(a,src.count(a))
 return src.replace(a,b)
s=one(s,'const priorTag="v0.2.4-rn-preview.1",publishedTag="v0.2.5-rn-preview.1",publishedBytes=65739576;','const priorTag="v0.2.5-rn-preview.1",legacyPrimaryTag="v0.2.4-rn-preview.1",publishedTag="v0.2.6-rn-preview.1",publishedBytes=65746408;')
s=one(s,'// This exact deployed revision upgrades only the verified prior main link.','// Upgrade only the known primary-link versions from the deployed revision.')
s=one(s,'if(pieces[0]===priorTag){link.href=','if(pieces[0]===priorTag||pieces[0]===legacyPrimaryTag){link.href=')
s=one(s,'if(tag===publishedTag&&release.href===releasePrefix+priorTag)release.href=releasePrefix+publishedTag','if(tag===publishedTag&&[releasePrefix+priorTag,releasePrefix+legacyPrimaryTag].includes(release.href))release.href=releasePrefix+publishedTag')
a=s.index('  // Keep both existing fallback anchors')
b=s.index('\n }\n function render()',a)
s=s[:a]+'''  // The owner requested removal of the whole visible previous/older version
  // row. Hide only that existing row; keep all GitHub release assets intact.
  // The unchanged React bundle may recreate the row on later renders.
  const older=Array.from(section.querySelectorAll("a")).find(a=>a.href===releasePrefix+"v0.2.0-rn-preview.1");
  if(older){const row=older.parentElement;row.hidden=true;row.style.display="none"}
'''.rstrip()+s[b:]
digest=hashlib.sha256(s.encode()).hexdigest()[:12]
new_counter=base/'assets'/f'apk-download-counter-{digest}.js'
new_counter.write_text(s)
old_name=old_counter.name
html=one((base/'index.html').read_text(),old_name,new_counter.name)
(base/'index.html').write_text(html)
sw=one((base/'sw.js').read_text(),old_name,new_counter.name)
sw=one(sw,'ward-conduct-review-5bd64115a652',f'ward-conduct-download-{digest}')
(base/'sw.js').write_text(sw)
assert old_counter.exists() and sha1(base/'assets/index-conduct-review-5bd64115a652.js')=='60f09a37eda7c1062b128cdb2bbe37078369472c'
files=[base/'index.html',base/'sw.js',new_counter]
manifest={'scope':'Link-only change; overlay on exact 45 source files of dpl_FcxTSdJ9a1i85xGvm42fK4tMfmz9. Retain old immutable assets and all untouched source files. Do not copy this manifest to the website.',
 'baseArtifactSHA256':hashlib.sha256(archive.read_bytes()).hexdigest(),
 'baseDeployment':'dpl_FcxTSdJ9a1i85xGvm42fK4tMfmz9',
 'release':{'tag':'v0.2.6-rn-preview.1','bytes':65746408,'sha256':'325cdaf8bb2bbbce325e9cc45678c8a57e2419f9182e90d138d930e04f610418','url':'https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.6-rn-preview.1/Ward-Planner-React-Native.apk'},
 'unchanged':{'mainBundle':'60f09a37eda7c1062b128cdb2bbe37078369472c','counterApi':'6f462fe8b4d3ebe4a1bfa609262903842264be5d','sharingApi':'20083a31b38149521e25ae08832808a01f85c557'},
 'changes':[{'path':'public/'+str(p.relative_to(base)),'sha1':sha1(p),'sha256':sha256(p),'bytes':p.stat().st_size} for p in files],
 'cacheVersion':f'ward-conduct-download-{digest}','newCounter':new_counter.name,'oldCounterRetained':old_name,
 'olderDownloadRow':'Hidden entirely per latest user request; releases remain on GitHub.'}
(workspace/'manifest.json').write_text(json.dumps(manifest,indent=2))
with ZipFile(root/'ward-v026-link-only-patch.zip','w',ZIP_DEFLATED) as z:
 for p in files:z.write(p,'public/'+str(p.relative_to(base)))
 z.write(workspace/'manifest.json','manifest.json')
print(json.dumps(manifest,indent=2))
