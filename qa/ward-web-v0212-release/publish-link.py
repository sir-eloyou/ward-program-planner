"""Apply only verified v0.2.12 release metadata to the approved immutable combined web review."""
import hashlib,json,re,sys,shutil
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
base=Path(sys.argv[1]).resolve();meta=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]).resolve()
assert meta['tag']=='v0.2.12-rn-preview.1' and meta['versionName']=='0.2.12' and meta['versionCode']==15
assert re.fullmatch(r'[a-f0-9]{64}',meta['sha256']) and isinstance(meta['size'],int) and meta['size']>0
assert meta['aliasName']=='Ward-Planner-v0.2.12.apk'
assert meta['canonicalName']=='Ward-Planner-React-Native.apk'
assert meta['snapshot']['checkedAt'] and meta['snapshot']['assets']
root=out/'public';api=out/'api';out.mkdir(parents=True,exist_ok=True)
shutil.copytree(base/'picker',root);api.mkdir()
m=json.loads((base/'proof/cumulative-proof.json').read_text())
for name,digest in m['files'].items():
 p=(base/'picker'/name.removeprefix('public/')) if name.startswith('public/') else (base/'proof'/name)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
old='apk-download-counter-dd2805c5190d.js';old_revision=m['revision'];new_revision='ward-refresh-20261229-7'
s=(root/'assets'/old).read_text()
s=once(s,'const priorTags=["v0.2.10-rn-preview.1"','const priorTags=["v0.2.11-rn-preview.1","v0.2.10-rn-preview.1"')
s=once(s,'publishedTag="v0.2.11-rn-preview.1",publishedBytes=67036243;',f'publishedTag="{meta["tag"]}",publishedBytes={meta["size"]};')
s=once(s,'const aliasName="Ward-Planner-v0.2.11.apk";',f'const aliasName="{meta["aliasName"]}";')
total=sum(a['downloads'] for a in meta['snapshot']['assets'])
assert total>=166
s=once(s,'const snapshot={status:"stale",totalDownloads:166,checkedAt:"2026-12-29T07:47:13Z"};',f'const snapshot={{status:"stale",totalDownloads:{total},checkedAt:{json.dumps(meta["snapshot"]["checkedAt"])}}};')
name='apk-download-counter-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js'
(root/'assets'/name).write_text(s)
for f in [root/'index.html',root/'sw.js']:
 f.write_text(once(once(f.read_text(),old,name),old_revision,new_revision))
(root/'ward-release.json').write_text(json.dumps({'revision':new_revision})+'\n')
a=(base/'proof/api/apk-download-count.mjs').read_text()
previous='const SEED='+json.dumps(m['snapshot'],separators=(',',':'))+';'
a=once(a,previous,'const SEED='+json.dumps(meta['snapshot'],separators=(',',':'))+';')
(api/'apk-download-count.mjs').write_text(a)
files=[{'path':str(p.relative_to(out)),'sha1':hashlib.sha1(p.read_bytes()).hexdigest(),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in out.rglob('*') if p.is_file()]
(out/'deployment-manifest.json').write_text(json.dumps({'reviewCommit':'6e9a15defc984c8161f5cace5c21c449dbcafc3e','revision':new_revision,'tag':meta['tag'],'verifiedHistoricalFloor':total,'apkSha256':meta['sha256'],'apkBytes':meta['size'],'assets':files},indent=2)+'\n')
print('Verified release overlay',new_revision,meta['tag'],total,name)
