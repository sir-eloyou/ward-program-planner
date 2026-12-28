from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,base64
C=Path.cwd();R=C/'ward-central-bikol-review';P=R/'public'
sha1=lambda p:hashlib.sha1(p.read_bytes()).hexdigest()
sha256=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old='ward-refresh-20261228-1';new='ward-refresh-20261228-2'
tag='v0.2.9-rn-preview.1';expected='fdc21d5c5de0cfe61294218253692d8b24d0607b7ebb2ce99426d25404316466'
url='https://github.com/sir-eloyou/ward-program-planner/releases/download/'+tag+'/Ward-Planner-React-Native.apk'
release=json.loads((C/'ward-v029-release.json').read_text())
assert release['tag_name']==tag and release['id']==500357558 and not release['draft'] and release['prerelease']
assert release['target_commitish']=='94b9a520b3d19270a007642ecc80717471535b81'
apk=next(a for a in release['assets'] if a['name']=='Ward-Planner-React-Native.apk')
assert (apk['id'],apk['size'],apk['digest'],apk['browser_download_url'])==(956229646,66980726,'sha256:'+expected,url)
alias_name='Ward-Planner-v0.2.9.apk'
alias_url=url.rsplit('/',1)[0]+'/'+alias_name
alias=next(a for a in release['assets'] if a['name']==alias_name)
assert alias['id']!=apk['id'] and (alias['size'],alias['digest'],alias['browser_download_url'])==(apk['size'],apk['digest'],alias_url)
actual=C/'Ward-Planner-React-Native-v029.apk'
assert sha256(C/'Ward-Planner-v0.2.9.apk')==expected and (C/'Ward-Planner-v0.2.9.apk').stat().st_size==apk['size']
assert sha256(actual)==expected and actual.stat().st_size==apk['size']
masset=next(a for a in release['assets'] if a['name']=='ward-planner-update.json')
manifest=C/'ward-v029-update.json'
assert sha256(manifest)=='ca419eb913ef0e5ec26696ca2036c7ab328e640fa2e0f47fedc8722c74703158'
assert masset['digest']=='sha256:'+sha256(manifest)
m=json.loads(manifest.read_text());assert m['versionCode']==12 and m['versionName']=='0.2.9' and m['apk']['sha256']==expected and m['apk']['url']==url and m['apk']['size']==apk['size']
current={'index.html':'532fe4fcb8f8acfa2cbdff0974306fd506bbcdda','sw.js':'9fb2ba36d532426d78c393fd12a9f9291245da0a','ward-release.json':'98555f11dc342915c596ba49eab5075ee4b9306c','assets/apk-download-counter-5f50bc4c3a2a.js':'b12cdcccab5e82093f275cffcb9ff2ebadc70406','assets/index-bikol-nav-2f6b5ad5eab7.js':'791a11ce225a2b994f3da5bdd13e4fd5cd4de939'}
# The main exact latest immutable asset SHA is the nav SHA from deployed source manifest.
current['assets/index-bikol-nav-2f6b5ad5eab7.js']='9f44e35ff20fad4d4bff6eb95cad0afc39e66873'
for n,d in current.items():assert sha1(P/n)==d,n
for n in ['index.html','sw.js','ward-release.json']:
 (R/('before-'+n)).write_bytes((P/n).read_bytes())
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
old_counter=P/'assets/apk-download-counter-5f50bc4c3a2a.js'
s=one(old_counter.read_text(),'const priorTags=["v0.2.7-rn-preview.1","v0.2.6-rn-preview.1","v0.2.5-rn-preview.1","v0.2.4-rn-preview.1"],publishedTag="v0.2.8-rn-preview.1",publishedBytes=66933393;',f'const priorTags=["v0.2.8-rn-preview.1","v0.2.7-rn-preview.1","v0.2.6-rn-preview.1","v0.2.5-rn-preview.1","v0.2.4-rn-preview.1"],publishedTag="{tag}",publishedBytes={apk["size"]};')
s=one(s,'const releasePrefix=',f'const aliasName="{alias_name}";\n const releasePrefix=')
s=one(s,'if(pieces.length!==2||!tagPattern.test(pieces[0])||pieces[1]!==assetName)return null;','if(pieces.length!==2||!tagPattern.test(pieces[0])||!(pieces[1]===assetName||(pieces[0]===publishedTag&&pieces[1]===aliasName)))return null;')
s=one(s,'if(priorTags.includes(pieces[0])){link.href="https://github.com"+repoPath+publishedTag+"/"+assetName;return {section,link,tag:publishedTag};}','if(priorTags.includes(pieces[0])||(pieces[0]===publishedTag&&pieces[1]===assetName)){link.href="https://github.com"+repoPath+publishedTag+"/"+aliasName;return {section,link,tag:publishedTag};}')
digest=hashlib.sha256(s.encode()).hexdigest()[:12];counter=P/'assets'/f'apk-download-counter-{digest}.js';counter.write_text(s)
for n in ['index.html','sw.js']:
 f=P/n;f.write_text(one(one(f.read_text(),old_counter.name,counter.name),old,new))
marker=P/'ward-release.json';marker.write_text(json.dumps({'revision':new})+'\n')
assert old_counter.exists() and sha1(P/'assets/index-bikol-nav-2f6b5ad5eab7.js')==current['assets/index-bikol-nav-2f6b5ad5eab7.js']
api=R/'api/apk-download-count.mjs'
base_api=C/'qa/ward-link-v029/base-count-api.mjs'
assert sha1(base_api)=='6f462fe8b4d3ebe4a1bfa609262903842264be5d'
api.parent.mkdir(parents=True,exist_ok=True)
api.write_bytes(base_api.read_bytes())
assert sha1(api)=='6f462fe8b4d3ebe4a1bfa609262903842264be5d'
before=api.read_text()
# Retain canonical eligibility, cache and network semantics. Count only a
# precisely named, same-digest, same-size alias asset from this exact release.
before_count='if(asset&&!counts.some(x=>x.tag===item.tag_name))counts.push({tag:item.tag_name,downloads:asset.download_count});'
after_count='''if(asset&&!counts.some(x=>x.tag===item.tag_name)){
   const version=item.tag_name.split("-rn-preview.")[0];
   const aliasName="Ward-Planner-"+version+".apk";
   const aliasUrl="https://github.com/"+REPO+"/releases/download/"+item.tag_name+"/"+aliasName;
   const aliases=item.assets.filter(a=>a?.name===aliasName&&a.state==="uploaded"&&a.browser_download_url===aliasUrl&&Number.isSafeInteger(a.download_count)&&a.download_count>=0&&Number.isSafeInteger(a.id)&&Number.isSafeInteger(asset.id)&&a.id!==asset.id&&Number.isSafeInteger(a.size)&&a.size>0&&a.size===asset.size&&typeof asset.digest==="string"&&/^sha256:[a-f0-9]{64}$/.test(asset.digest)&&a.digest===asset.digest);
   const alias=aliases.length===1?aliases[0]:null;
   const total=asset.download_count+(alias?.download_count||0);
   counts.push({tag:item.tag_name,downloads:Number.isSafeInteger(total)?total:asset.download_count});
  }'''
api.write_text(one(before,before_count,after_count))
paths=[P/'index.html',P/'sw.js',marker,counter,api]
rows=[{'file':str(f.relative_to(R)),'sha':sha1(f),'size':f.stat().st_size,'data':base64.b64encode(f.read_bytes()).decode()} for f in paths]
result={'scope':'link-only v0.2.9 official release; keep every other exact live source file','baseDeployment':'dpl_9vgKCQxXx3UTcPewUVy6ErNrHW9A','release':{'tag':tag,'releaseId':release['id'],'assetId':apk['id'],'bytes':apk['size'],'sha256':expected,'url':alias_url,'canonicalUrl':url,'aliasAssetId':alias['id']},'cacheVersion':new,'newCounter':counter.name,'oldCounterRetained':old_counter.name,'files':[{k:v for k,v in x.items() if k!='data'} for x in rows]}
(R/'manifest.json').write_text(json.dumps(result,indent=2));(C/'ward-v029-link-vercel-files.json').write_text(json.dumps(rows,indent=2))
with ZipFile(C/'ward-v029-link-only-patch.zip','w',ZIP_DEFLATED) as z:
 for f in paths:z.write(f,str(f.relative_to(R)))
print(json.dumps(result,indent=2))
