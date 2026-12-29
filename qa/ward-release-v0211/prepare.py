"""Exact v5→v6 link-only candidate from signed artifact; no production publish."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,hashlib,sys
ROOT=Path.cwd();W=ROOT/'ward-central-bikol-review';P=W/'public';OUT=ROOT/'ward-release-v0211';OUT.mkdir(exist_ok=True)
C=Path(sys.argv[1]);sha256=lambda b:hashlib.sha256(b).hexdigest()
apk=C/'Ward-Planner-React-Native.apk';m=json.loads((C/'ward-planner-update.json').read_text())
assert m['versionName']=='0.2.11' and m['versionCode']==14 and m['tag']=='v0.2.11-rn-preview.1'
assert m['package']=='com.angelocaringal.wardplanner.nativepreview' and m['signerSha256']=='fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c'
assert apk.stat().st_size==m['apk']['size'] and sha256(apk.read_bytes())==m['apk']['sha256']
assert m['apk']['url']=='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.11-rn-preview.1/Ward-Planner-React-Native.apk'
assert json.loads((P/'ward-release.json').read_text())['revision']=='ward-refresh-20261228-5'
for n in ['index.html','sw.js']:(W/('before-'+n)).write_bytes((P/n).read_bytes())
old_counter=P/'assets/apk-download-counter-5b1b2eaa24dd.js'
assert hashlib.sha1(old_counter.read_bytes()).hexdigest()=='80104772ab6de67b05eb2b6fcfc2c6461121ee7e'
def replace_once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
s=old_counter.read_text()
s=replace_once(s,'const priorTags=["v0.2.9-rn-preview.1"','const priorTags=["v0.2.10-rn-preview.1","v0.2.9-rn-preview.1"')
s=replace_once(s,'publishedTag="v0.2.10-rn-preview.1",publishedBytes=67030435','publishedTag="v0.2.11-rn-preview.1",publishedBytes='+str(m['apk']['size']))
s=replace_once(s,'const aliasName="Ward-Planner-v0.2.10.apk";','const aliasName="Ward-Planner-v0.2.11.apk";')
counter=P/'assets'/('apk-download-counter-'+sha256(s.encode())[:12]+'.js');counter.write_text(s)
for f in [P/'index.html',P/'sw.js']:
 f.write_text(replace_once(replace_once(f.read_text(),old_counter.name,counter.name),'ward-refresh-20261228-5','ward-refresh-20261228-6'))
(P/'ward-release.json').write_text(json.dumps({'revision':'ward-refresh-20261228-6'})+'\n')
names=['public/index.html','public/sw.js','public/ward-release.json',str(counter.relative_to(W))]
files=[{'file':n,'sha':hashlib.sha1((W/n).read_bytes()).hexdigest(),'size':(W/n).stat().st_size} for n in names]
with ZipFile(OUT/'Ward-v0211-web-link-only-overlay.zip','w',ZIP_DEFLATED) as patch:
 for n in names:patch.write(W/n,n)
proof={'scope':'review only; no publish','baseDeployment':'dpl_978sfzTfL2hu7Y7BPKYVkzuwmM4X','revision':'ward-refresh-20261228-6','release':m,'files':files,'overlaySha256':sha256((OUT/'Ward-v0211-web-link-only-overlay.zip').read_bytes())}
(OUT/'web-release-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('Prepared verified exact web overlay from signed APK metadata:',m['apk'])
