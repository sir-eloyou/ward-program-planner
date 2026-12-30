import pathlib,shutil,hashlib,json,re,sys
R=pathlib.Path(sys.argv[1]);B=R/'base/candidate';M=R/'mobile/candidate';L=R/'live15';C=R/'candidate'
rev='ward-refresh-20261230-mobile-preview-16'
old14='ward-refresh-20261230-paper-banner-14'
old15='ward-refresh-20261230-paper-banner-15'
oldreview='ward-refresh-20261230-mobile-preview-review-15'
oldapp='index-paper-review-fe4f59839bb2.js'
newapp='index-mobile-preview-a398cf6d98d9.js'
style='ward-mobile-preview-2f3bd5d670f2.css'
oldmeta='apk-download-counter-bb81d6fa0415.js';newmeta='apk-download-counter-711449edc670.js'
live_sha={'index.html':'79cd21e2c8c0df679c9608af8d7d4901ab25193d','sw.js':'e030d626e262043638e7f0fa98c72016d7e663fd','ward-release.json':'17114194d3e779591467735c06e3a911d3f69290',newmeta:'c0f80417913d666a411a8a8de64cc231f8a927c5'}
for f,h in live_sha.items():assert hashlib.sha1((L/f).read_bytes()).hexdigest()==h,f
for f in ['index.html','sw.js']:
 assert (B/f).read_text().replace(old14,old15).replace(oldmeta,newmeta)==(L/f).read_text()
assert (L/'ward-release.json').read_bytes()==(B/'ward-release.json').read_bytes() # preexisting stale marker reconciled with new release
proof=json.loads((R/'mobile/proof/mobile-preview-proof.json').read_text())
for f,h in proof['changed'].items():assert hashlib.sha256((M/f).read_bytes()).hexdigest()==h,f
shutil.copytree(M,C);shutil.copy2(L/newmeta,C/'assets'/newmeta)
for f in ['index.html','sw.js']:
 s=(M/f).read_text()
 assert oldreview in s and oldmeta in s
 (C/f).write_text(s.replace(oldreview,rev).replace(oldmeta,newmeta))
(C/'ward-release.json').write_text(json.dumps({'revision':rev})+'\n')
# Independent patch direction: latest live .15 shell + exact approved review changes.
rename={oldapp:newapp,**{f'{x}-paper-review-fe4f59839bb2.js':f'{x}-mobile-preview-a398cf6d98d9.js' for x in ['jspdf','html2canvas','index-es','purify']}}
idx=(L/'index.html').read_text().replace(old15,rev).replace(oldapp,newapp).replace('</html>','<link rel="stylesheet" href="/assets/'+style+'">\n</html>')
assert idx==(C/'index.html').read_text()
sw=(L/'sw.js').read_text().replace(old15,rev)
for a,b in rename.items():sw=sw.replace(a,b)
sw=sw.replace('"/assets/'+newapp+'"','"/assets/'+newapp+'","/assets/'+style+'"')
assert sw==(C/'sw.js').read_text()
for f in B.rglob('*'):
 if f.is_file() and f.relative_to(B).as_posix() not in ['index.html','sw.js','ward-release.json']:
  assert (C/f.relative_to(B)).read_bytes()==f.read_bytes(),f
for f in M.rglob('*'):
 if f.is_file() and f.relative_to(M).as_posix() not in ['index.html','sw.js','ward-release.json']:
  assert (C/f.relative_to(M)).read_bytes()==f.read_bytes(),f
assert (C/'assets'/newmeta).read_bytes()==(L/newmeta).read_bytes()
p={'revision':rev,'baseDeployment':'dpl_3Ee1yXc2LDmrUnqEQaWo2HStkfNR','files':{f.relative_to(C).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in C.rglob('*') if f.is_file()}}
(R/'release-proof.json').write_text(json.dumps(p,indent=2))
