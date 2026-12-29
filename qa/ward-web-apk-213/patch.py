from pathlib import Path
import hashlib,json,sys,shutil
base,out,proof,meta=map(Path,sys.argv[1:]);proof.mkdir(parents=True,exist_ok=True)
m=json.loads(meta.read_text());assert m['tag']=='v0.2.13-rn-preview.1' and m['alias']=='Ward-Planner-v0.2.13.apk' and m['bytes']>60000000 and len(m['sha256'])==64 and m['floor']>=229
oldrev='ward-refresh-20261229-home-templates-9-review';newrev='ward-refresh-20261229-apk-213-10'
old='apk-download-counter-f3a124edb86f.js';source=(base/'assets'/old).read_bytes()
assert hashlib.sha256(source).hexdigest()=='f3a124edb86f8dadf3de84de122a869e2d13dc991d8bbce249a45ccab7986bc9'
assert json.loads((base/'ward-release.json').read_text())['revision']==oldrev
shutil.copytree(base,out)
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
s=source.decode()
s=once(s,'const priorTags=["v0.2.11-rn-preview.1"','const priorTags=["v0.2.12-rn-preview.1","v0.2.11-rn-preview.1"')
s=once(s,'publishedTag="v0.2.12-rn-preview.1",publishedBytes=67047711',f'publishedTag="{m["tag"]}",publishedBytes={m["bytes"]}')
s=once(s,'const aliasName="Ward-Planner-v0.2.12.apk"','const aliasName="'+m['alias']+'"')
s=once(s,'{status:"stale",totalDownloads:174,checkedAt:"2026-12-29T11:43:25.000Z"}','{status:"stale",totalDownloads:'+str(m['floor'])+',checkedAt:"'+m['checkedAt']+'"}')
asset='apk-download-counter-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js';(out/'assets'/asset).write_text(s)
for p in [out/'index.html',out/'sw.js']:p.write_text(once(once(p.read_text(),old,asset),oldrev,newrev))
(out/'ward-release.json').write_text(json.dumps({'revision':newrev})+'\n')
files=['index.html','sw.js','ward-release.json','assets/'+asset]
for f in base.rglob('*'):
 if f.is_file() and str(f.relative_to(base)) not in files: assert (out/f.relative_to(base)).read_bytes()==f.read_bytes()
# Explicitly preserve Home-only templates app bundle.
app='assets/index-home-templates-3cfabc13eb34.js'
assert hashlib.sha256((out/app).read_bytes()).hexdigest()=='3cfabc13eb3403f37e28c76f76ce012262ef404c88a64866ea6c16fd76b3328a'
(proof/'release-proof.json').write_text(json.dumps({'baseRevision':oldrev,'revision':newrev,'metadata':m,'unchangedAppSha256':hashlib.sha256((out/app).read_bytes()).hexdigest(),'files':{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in files}},indent=2)+'\n')
print('Only web metadata:',newrev,asset,m)
