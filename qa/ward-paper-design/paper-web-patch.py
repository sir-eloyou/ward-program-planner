from pathlib import Path
import hashlib,json,re,shutil,sys,zipfile
R=Path(__file__).resolve().parent
base,out,proof,apk,license_dir=map(Path,sys.argv[1:])
oldrev='ward-refresh-20261230-mobile-preview-16';newrev='ward-refresh-20261230-paper-type-review-17'
oldapp='index-mobile-preview-a398cf6d98d9.js';oldcss='ward-paper-review-94367ebf80a2.css'
oldsha='f9e597595a6bd10a5b0f1c0cdf5fa92b544bba01c3183efb5ebc6a67591987c5'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b,1)
assert json.loads((base/'ward-release.json').read_text())=={'revision':oldrev}
assert sha(base/'assets'/oldapp)==oldsha
assert sha(apk)=='872ff14bcdb06d27213337d23f729082233346e152d86f022e420ee7c2030914'
# Preserve exact latest integrated web shell, metadata, diagnostics, mobile toolbar,
# hymn links, backend and counter. Only paper design, graph and fonts change.
shutil.copytree(base,out);proof.mkdir(parents=True,exist_ok=True)
s=(base/'assets'/oldapp).read_text()
p=s.index('const Paper=(()=>{');q=s.index('})();',p)+5
s=s[:p]+'const Paper=(()=>{'+(R/'design.js').read_text().replace('module.exports=','return ')+'})();'+s[q:]
p=s.index('function wardPaperModern(program)');q=s.index('function cl({doc:e}){',p)
s=s[:p]+(R/'paper-helper.js').read_text()+'\n'+s[q:]
assert s.count('function WardPaperPicker')==1 and s.count('function wardPaperPdf')==1
chunks=['jspdf','html2canvas','index-es','purify']
oldchunks=[name+'-mobile-preview-a398cf6d98d9.js' for name in chunks]
chunkbytes={name:(base/'assets'/name).read_bytes() for name in oldchunks}
seed=hashlib.sha256(s.encode()+b''.join(chunkbytes.values())).hexdigest()[:12]
appnew='index-paper-type-'+seed+'.js'
rename={oldapp:appnew};rename.update({old:name+'-paper-type-'+seed+'.js' for old,name in zip(oldchunks,chunks)})
css=(R/'paper-style.css').read_bytes();cssnew='ward-paper-type-'+hashlib.sha256(css).hexdigest()[:12]+'.css';rename[oldcss]=cssnew
def retarget(s):
 for old,new in rename.items():s=s.replace(old,new)
 return s
(out/'assets'/appnew).write_text(retarget(s))
newchunks=[]
for name,blob in chunkbytes.items():
 target=rename[name];(out/'assets'/target).write_text(retarget(blob.decode()));newchunks.append('assets/'+target)
(out/'assets'/cssnew).write_bytes(css)
fonts={
 'res/vw.ttf':('ward-type-lora-9eeea69b34ba.ttf','9eeea69b34ba451addca0ffbcde56c3a8ca45e6ed4bfa9ecfec3087d224fe9e0'),
 'res/2D.ttf':('ward-type-sans-4f3cdab5acc1.ttf','4f3cdab5acc10ff56b09840a43ee64d2cd4a549b236047931bb00ea8a4f31b6b'),
 'res/y7.ttf':('ward-type-semi-1c5cc1a213f6.ttf','1c5cc1a213f6afa2f1a402904ee3a0226bf479cecd77d0796c0b935ba6565fbf'),
 'res/NX.ttf':('ward-type-bold-5657e4ac5604.ttf','5657e4ac5604b92ed109eb5ffa2dc62b532dd656a2b7a1d76fe2051e3d70f6fe')}
fontassets=[]
with zipfile.ZipFile(apk) as z:
 for source,(dest,digest) in fonts.items():
  blob=z.read(source);assert hashlib.sha256(blob).hexdigest()==digest
  (out/'assets'/dest).write_bytes(blob);fontassets.append('assets/'+dest)
licenses=[]
for name in ('Lora-OFL.txt','SourceSans3-OFL.txt'):
 target='assets/ward-type-'+name;shutil.copyfile(license_dir/name,out/target);licenses.append(target)
idx=retarget(once((base/'index.html').read_text(),oldrev,newrev));(out/'index.html').write_text(idx)
sw=retarget(once((base/'sw.js').read_text(),oldrev,newrev))
for path in ['assets/'+cssnew,*newchunks,*fontassets]:
 if '"/'+path+'"' not in sw:sw=once(sw,'"/assets/'+appnew+'"','"/assets/'+appnew+'","/'+path+'"')
(out/'sw.js').write_text(sw);(out/'ward-release.json').write_text(json.dumps({'revision':newrev})+'\n')
changed=['index.html','sw.js','ward-release.json','assets/'+appnew,'assets/'+cssnew]+newchunks+fontassets+licenses
for f in base.rglob('*'):
 if f.is_file() and str(f.relative_to(base)) not in changed:assert (out/f.relative_to(base)).read_bytes()==f.read_bytes(),f
(proof/'paper-proof.json').write_text(json.dumps({'base':oldrev,'revision':newrev,'app':appnew,'style':cssnew,'changed':{f:sha(out/f) for f in changed},'deployed':False},indent=2)+'\n')
