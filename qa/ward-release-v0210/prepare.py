"""Review-only patch: extend exact approved web overlay with versioned APK link.
No website changes, no release upload. Only accept exact candidate APK + manifest."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
import json,hashlib,shutil,sys
ROOT=Path.cwd();OUT=ROOT/'ward-release-preflight';BASE=ROOT/'ward-central-bikol-review'
C=Path(sys.argv[1]);W=BASE;OUT.mkdir(exist_ok=True)
sha256=lambda b:hashlib.sha256(b).hexdigest()
apk=C/'Ward-Planner-React-Native.apk';m=json.loads((C/'ward-planner-update.json').read_text())
assert m['versionName']=='0.2.10' and m['versionCode']==13 and m['tag']=='v0.2.10-rn-preview.1'
assert m['package']=='com.angelocaringal.wardplanner.nativepreview' and m['signerSha256']=='fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c'
assert apk.stat().st_size==m['apk']['size'] and sha256(apk.read_bytes())==m['apk']['sha256']
assert m['apk']['url']=='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.10-rn-preview.1/Ward-Planner-React-Native.apk'
outer=ZipFile(ROOT/'ward-web-cta-review/Ward-under-subtitle-CTA-evidence.zip');inner=outer.read('ward-combined-theme-review.zip')
assert sha256(inner)=='da710c0a6e8198ffdfcdb377b286c27d5feab9e14850b8f53cdbc874ef1ffe4a'
z=ZipFile(BytesIO(inner));names=z.namelist()
z.extractall(W);P=W/'public';
for n in ['index.html','sw.js']:(W/('before-'+n)).write_bytes((P/n).read_bytes())
old_counter=P/'assets/apk-download-counter-f2bc141dceed.js'
assert hashlib.sha1(old_counter.read_bytes()).hexdigest()=='05e3cc452478d2f1d86c0498f9bcef8563002ad9'
def replace_once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
s=old_counter.read_text()
s=replace_once(s,'const priorTags=["v0.2.8-rn-preview.1"','const priorTags=["v0.2.9-rn-preview.1","v0.2.8-rn-preview.1"')
s=replace_once(s,'publishedTag="v0.2.9-rn-preview.1",publishedBytes=66980726','publishedTag="v0.2.10-rn-preview.1",publishedBytes='+str(m['apk']['size']))
s=replace_once(s,'const aliasName="Ward-Planner-v0.2.9.apk";','const aliasName="Ward-Planner-v0.2.10.apk";')
s=replace_once(s,'pieces[0]===publishedTag&&pieces[1]===aliasName','(priorTags.includes(pieces[0])||pieces[0]===publishedTag)&&pieces[1]==="Ward-Planner-"+pieces[0].split("-rn-preview.")[0]+".apk"')
counter=P/'assets'/('apk-download-counter-'+sha256(s.encode())[:12]+'.js');counter.write_text(s)
for f in [P/'index.html',P/'sw.js']:
 f.write_text(replace_once(replace_once(f.read_text(),old_counter.name,counter.name),'ward-refresh-20261228-3','ward-refresh-20261228-4'))
(P/'ward-release.json').write_text(json.dumps({'revision':'ward-refresh-20261228-4'})+'\n')
names.append(str(counter.relative_to(W)))
files=[{'file':n,'sha':hashlib.sha1((W/n).read_bytes()).hexdigest(),'size':(W/n).stat().st_size} for n in names]
with ZipFile(OUT/'Ward-combined-v0210-web-review-overlay.zip','w',ZIP_DEFLATED) as patch:
 for n in names:patch.write(W/n,n)
(OUT/'web-release-proof.json').write_text(json.dumps({'scope':'review only; no publish','baseDeployment':'dpl_AKDPUrYeFLcr5xa7QpXzApzotwT9','revision':'ward-refresh-20261228-4','sourceOverlaySha256':sha256(inner),'release':m,'files':files,'overlaySha256':sha256((OUT/'Ward-combined-v0210-web-review-overlay.zip').read_bytes())},indent=2)+'\n')
print('Prepared verified exact web overlay from signed APK metadata:',m['apk'])
