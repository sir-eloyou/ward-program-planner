import hashlib,json,pathlib,re,shutil,sys
R=pathlib.Path(__file__).parent; source=pathlib.Path(sys.argv[1])
C=R/'candidate'
assert source.is_dir() and not C.exists()
def hashes(p):return {str(f.relative_to(p)):hashlib.sha1(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}
before=hashes(source);assert before['assets/index-mobile-preview-a398cf6d98d9.js']=='0ac16e6e54550bed2658d1b83e6359f3843fcb7b'
assert before['assets/apk-download-counter-711449edc670.js']=='c0f80417913d666a411a8a8de64cc231f8a927c5'
assert before['assets/ward-mobile-preview-2f3bd5d670f2.css']=='6c743e51ad9d1680d1ab56813b58c6bed9825c1b'
shutil.copytree(source,C)
old=json.loads((C/'ward-release.json').read_text())['revision'];assert old=='ward-refresh-20261230-mobile-preview-16'
rev='ward-refresh-20261230-script-fullscreen-review-17';added=[]
for suffix in ['js','css']:
 raw=(R/f'ward-script-fullscreen.{suffix}').read_bytes();name='ward-script-fullscreen-'+hashlib.sha256(raw).hexdigest()[:12]+'.'+suffix
 p='assets/'+name;(C/p).write_bytes(raw);added.append(p)
idx=C/'index.html';s=idx.read_text();assert s.count(old)==1
marker='<script defer src="/assets/ward-android-banner-40901aaf2200.js"></script>'
assert s.count(marker)==1
s=s.replace(old,rev).replace(marker,marker+'\n<link rel="stylesheet" href="/'+added[1]+'">\n<script defer src="/'+added[0]+'"></script>');idx.write_text(s)
sw=C/'sw.js';s=sw.read_text();assert s.count(old)==1
m=re.search(r'^const assets=(\[.*\])$',s,re.M);assert m
xs=json.loads(m[1]);assert all('/'+a not in xs for a in added)
s=s[:m.start(1)]+json.dumps(xs+['/'+a for a in added],separators=(',',':'))+s[m.end(1):]
sw.write_text(s.replace(old,rev))
(C/'ward-release.json').write_text(json.dumps({'revision':rev})+'\n')
after=hashes(C)
assert set(after)-set(before)==set(added) and set(before)-set(after)==set()
assert {k for k in before if before[k]!=after[k]}=={'index.html','sw.js','ward-release.json'}
(R/'proof').mkdir(exist_ok=True);(R/'proof'/'source-proof.json').write_text(json.dumps({'base':old,'revision':rev,'files':after,'changed':sorted(['index.html','sw.js','ward-release.json']+added)},indent=2))
print('PASS exact base graph and metadata preserved:',len(before),'source files; only 3 shell metadata files + 2 isolated reader assets')
