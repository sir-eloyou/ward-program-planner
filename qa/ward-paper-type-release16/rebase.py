from pathlib import Path
import hashlib,json,re,shutil,sys
R=Path(__file__).resolve().parent
base=R/'base/candidate';paper=R/'paper/candidate';out=R/'candidate';proofdir=R/'proof';proofdir.mkdir(exist_ok=True)
oldrev='ward-refresh-20261230-mobile-actions-script-17';newrev='ward-refresh-20261230-paper-type-release16-18'
oldapp='index-mobile-preview-a398cf6d98d9.js';newapp='index-paper-type-91030ef5c0cc.js'
oldcss='ward-paper-review-94367ebf80a2.css';newcss='ward-paper-type-c16eae5fbd59.css'
oldcounter='apk-download-counter-711449edc670.js';oldbanner='ward-android-banner-40901aaf2200.js'
oldtag='v0.2.15-rn-preview.1';newtag='v0.2.16-rn-preview.1';apksha='c14c64486d1ad743d5d52d5cf5ae49084643f6443816bbeaeabd81cea1c4c7b5';apkbytes=67363299
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b,1)
bproof=json.loads((R/'base/release-proof.json').read_text());pproof=json.loads((R/'paper/proof/paper-proof.json').read_text())
assert bproof['revision']==oldrev and pproof['base']=='ward-refresh-20261230-mobile-preview-16'
assert pproof['app']==newapp and pproof['style']==newcss
assert json.loads((base/'ward-release.json').read_text())=={'revision':oldrev}
for f,h in bproof['files'].items():assert sha(base/f)==h,(f,'latest base')
for f,h in pproof['changed'].items():assert sha(paper/f)==h,(f,'approved paper')
assert sha(base/'assets'/oldapp)=='f9e597595a6bd10a5b0f1c0cdf5fa92b544bba01c3183efb5ebc6a67591987c5'
manifest=R/'manifest16.json';assert sha(manifest)=='7f15f6821256ebe228a8fcb70995006dd157fc50719ebf79f35af5ebb9c86e9c'
m=json.loads(manifest.read_text())
assert m['versionCode']==19 and m['versionName']=='0.2.16' and m['tag']==newtag and m['apk']['sha256']==apksha and m['apk']['size']==apkbytes and m['apk']['fileName']=='Ward-Planner-React-Native.apk'
assert m['apk']['url']=='https://github.com/sir-eloyou/ward-program-planner/releases/download/'+newtag+'/Ward-Planner-React-Native.apk'
count=json.loads((R/'live-count.json').read_text())
assert count['status'] in ['ok','stale'] and count['scope']=='public-primary-apk-downloads' and isinstance(count['totalDownloads'],int) and count['totalDownloads']>=350
assert isinstance(count['checkedAt'],str) and len(count['checkedAt'])<60
shutil.copytree(base,out)
newassets=[k for k in pproof['changed'] if k.startswith('assets/')]
for path in newassets:
 assert not (out/path).exists(),path
 shutil.copyfile(paper/path,out/path)
 assert sha(out/path)==pproof['changed'][path]
counter=(base/'assets'/oldcounter).read_text()
counter=once(counter,'priorTags=["v0.2.14-rn-preview.1"','priorTags=["v0.2.15-rn-preview.1","v0.2.14-rn-preview.1"')
counter=once(counter,'publishedTag="v0.2.15-rn-preview.1",publishedBytes=67133823','publishedTag="v0.2.16-rn-preview.1",publishedBytes=67363299')
counter=once(counter,'aliasName="Ward-Planner-v0.2.15.apk"','aliasName="Ward-Planner-v0.2.16.apk"')
match=re.search(r'const snapshot=\{status:"stale",totalDownloads:\d+,checkedAt:"[^"]+"\};',counter);assert match
counter=once(counter,match.group(0),'const snapshot={status:"stale",totalDownloads:'+str(count['totalDownloads'])+',checkedAt:'+json.dumps(count['checkedAt'])+'};')
countername='apk-download-counter-'+hashlib.sha256(counter.encode()).hexdigest()[:12]+'.js'
(out/'assets'/countername).write_text(counter)
banner=(base/'assets'/oldbanner).read_text()
for old,new in [
 ('changes:"See the official release notes for fixes and changes."','changes:"See the official release notes for fixes and changes.",paper16:"New handout designs, typography, borders and icons."'),
 ('changes:"Tingnan ang opisyal na release notes para sa mga pagbabago at pag-aayos."','changes:"Tingnan ang opisyal na release notes para sa mga pagbabago at pag-aayos.",paper16:"Mga bagong disenyo ng handout, tipo ng teksto, bordura at icon."'),
 ('changes:"Tan-awa ang opisyal nga release notes alang sa mga kausaban ug pag-ayo."','changes:"Tan-awa ang opisyal nga release notes alang sa mga kausaban ug pag-ayo.",paper16:"Bag-ong mga disenyo sa handout, tipo sa teksto, bordura ug icon."'),
 ('const desc=el("p","ward-release-description",fix?w.fixed:w.changes);','const desc=el("p","ward-release-description",fix?w.fixed:meta.version==="v0.2.16"?w.paper16:w.changes);')]:
 banner=once(banner,old,new)
bannername='ward-android-banner-'+hashlib.sha256(banner.encode()).hexdigest()[:12]+'.js'
(out/'assets'/bannername).write_text(banner)
renames={oldrev:newrev,oldapp:newapp,oldcss:newcss,oldcounter:countername,oldbanner:bannername}
for kind in ('jspdf','html2canvas','index-es','purify'):renames[kind+'-mobile-preview-a398cf6d98d9.js']=kind+'-paper-type-91030ef5c0cc.js'
index=(base/'index.html').read_text()
for a,b in renames.items():
 if a in index:index=once(index,a,b)
assert all(x in index for x in [newapp,newcss,countername,bannername,'ward-script-fullscreen-de21feb57ca1.js','ward-script-fullscreen-eab9f2144cf5.css','ward-mobile-actions-7faa1b07918f.css','ward-mobile-preview-2f3bd5d670f2.css'])
(out/'index.html').write_text(index)
sw=(base/'sw.js').read_text()
for a,b in renames.items():sw=once(sw,a,b)
for path in newassets:
 if path.endswith('.ttf'):sw=once(sw,'"/assets/'+newapp+'"','"/assets/'+newapp+'","/'+path+'"')
assert all(x in sw for x in [newapp,newcss,countername,bannername,'ward-script-fullscreen-de21feb57ca1.js','ward-script-fullscreen-eab9f2144cf5.css','ward-mobile-actions-7faa1b07918f.css','ward-mobile-preview-2f3bd5d670f2.css'])
(out/'sw.js').write_text(sw);(out/'ward-release.json').write_text(json.dumps({'revision':newrev})+'\n')
changed=['index.html','sw.js','ward-release.json',*newassets,'assets/'+countername,'assets/'+bannername]
for f in base.rglob('*'):
 if f.is_file() and str(f.relative_to(base)) not in changed:assert (out/f.relative_to(base)).read_bytes()==f.read_bytes(),f
files={str(f.relative_to(out)):sha(f) for f in out.rglob('*') if f.is_file()}
p={'baseDeployment':'dpl_HCy2DF7mY3iteLH5hBxu1z3zJv8F','base':oldrev,'revision':newrev,'sourcePaperCommit':'95ac5673ba184294c350a85dcea5ce39e1fbde47','androidTag':newtag,'androidSha':apksha,'androidBytes':apkbytes,'count':count,'counter':countername,'banner':bannername,'files':files,'changed':{path:files[path] for path in changed}}
(R/'release-proof.json').write_text(json.dumps(p,indent=2)+'\n')
print('PASS immutable base, exact approved paper graph, .16 public manifest and latest cumulative counter',len(files),len(changed),count['totalDownloads'])
