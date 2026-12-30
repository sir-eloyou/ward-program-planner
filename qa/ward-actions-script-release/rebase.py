import pathlib,shutil,hashlib,json,re,sys
R=pathlib.Path(sys.argv[1]);B=R/'base/candidate';A=R/'actions/candidate';S=R/'script/candidate';C=R/'candidate'
old='ward-refresh-20261230-mobile-preview-16';new='ward-refresh-20261230-mobile-actions-script-17'
bp=json.loads((R/'base/release-proof.json').read_text());ap=json.loads((R/'actions/proof/actions-proof.json').read_text());sp=json.loads((R/'script/proof/source-proof.json').read_text())
assert bp['revision']==ap['base']==sp['base']==old
for proof,root,algorithm,key in [(bp,B,hashlib.sha256,'files'),(ap,A,hashlib.sha256,'allFiles'),(sp,S,hashlib.sha1,'files')]:
 for f,h in proof[key].items():assert algorithm((root/f).read_bytes()).hexdigest()==h,f
shutil.copytree(B,C)
assets={'actions':'ward-mobile-actions-7faa1b07918f.css','script':'ward-script-fullscreen-de21feb57ca1.js','scriptcss':'ward-script-fullscreen-eab9f2144cf5.css'}
for k,n in assets.items():shutil.copy2((A if k=='actions' else S)/'assets'/n,C/'assets'/n)
# Keep approved Script loader location and append the exact independent actions stylesheet.
idx=(S/'index.html').read_text().replace(sp['revision'],new)
idx=idx.replace('</html>','<link rel="stylesheet" href="/assets/'+assets['actions']+'">\n</html>')
(C/'index.html').write_text(idx)
# Independent reverse order proof: adding Script loader to the exact actions shell yields identical index bytes.
rev_idx=(A/'index.html').read_text().replace(ap['revision'],new)
marker='<link rel="stylesheet" href="/assets/ward-mobile-preview-2f3bd5d670f2.css">'
assert rev_idx.count(marker)==1
rev_idx=rev_idx.replace(marker,'<link rel="stylesheet" href="/assets/'+assets['scriptcss']+'">\n<script defer src="/assets/'+assets['script']+'"></script>\n'+marker)
assert rev_idx==idx
sw=(S/'sw.js').read_text().replace(sp['revision'],new)
m=re.search(r'const assets=(\[.*?\])\n',sw);assert m
paths=json.loads(m.group(1));paths.append('/assets/'+assets['actions']);assert len(paths)==len(set(paths))
assert all((C/n.lstrip('/')).is_file() for n in paths if n!='/')
(C/'sw.js').write_text(sw[:m.start(1)]+json.dumps(paths,separators=(',',':'))+sw[m.end(1):])
(C/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
changed=['index.html','sw.js','ward-release.json']
for f,h in bp['files'].items():
 if f not in changed:assert hashlib.sha256((C/f).read_bytes()).hexdigest()==h,f
for k,n in assets.items():assert (C/'assets'/n).read_bytes()==((A if k=='actions' else S)/'assets'/n).read_bytes()
(R/'release-proof.json').write_text(json.dumps({'base':old,'revision':new,'files':{f.relative_to(C).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in C.rglob('*') if f.is_file()}},indent=2))
