from pathlib import Path
import hashlib,json,sys,shutil
base,out,proof,meta=map(Path,sys.argv[1:]);proof.mkdir(parents=True,exist_ok=True)
m=json.loads(meta.read_text());assert m['tag']=='v0.2.14-rn-preview.1' and m['alias']=='Ward-Planner-v0.2.14.apk' and m['bytes']>60000000 and len(m['sha256'])==64 and m['floor']>=317
oldrev='ward-refresh-20261229-apk-213-10';newrev='ward-refresh-20261230-apk-214-11'
old='apk-download-counter-4575395375aa.js';source=(base/'assets'/old).read_bytes()
assert hashlib.sha1(source).hexdigest()=='605ade44ffaf84afbd7c3a89c0ec94a4eb2f15b4'
assert json.loads((base/'ward-release.json').read_text())['revision']==oldrev
live=json.loads((meta.parent/'live-static.json').read_text())
assert len(live)==94
for file,sha in live.items():
 assert (base/file).is_file() and hashlib.sha1((base/file).read_bytes()).hexdigest()==sha, file
shutil.copytree(base,out)
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
s=source.decode()
s=once(s,'const priorTags=["v0.2.12-rn-preview.1"','const priorTags=["v0.2.13-rn-preview.1","v0.2.12-rn-preview.1"')
s=once(s,'publishedTag="v0.2.13-rn-preview.1",publishedBytes=67097015',f'publishedTag="{m["tag"]}",publishedBytes={m["bytes"]}')
s=once(s,'const aliasName="Ward-Planner-v0.2.13.apk"','const aliasName="'+m['alias']+'"')
s=once(s,'{status:"stale",totalDownloads:230,checkedAt:"2026-12-29T16:50:19.190Z"}','{status:"stale",totalDownloads:'+str(m['floor'])+',checkedAt:"'+m['checkedAt']+'"}')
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

# Emit only the four changed public files, not credentials or environment data, for exact Vercel API deployment.
import base64
for f in files:
 b=(out/f).read_bytes(); encoded=base64.b64encode(b).decode('ascii'); print('WEBFILE '+json.dumps({'path':'public/'+f,'sha1':hashlib.sha1(b).hexdigest(),'sha256':hashlib.sha256(b).hexdigest(),'size':len(b),'chunks':(len(encoded)+899)//900}))
 for i in range(0,len(encoded),900): print('WEBCHUNK '+f+' '+str(i//900)+' '+encoded[i:i+900])
