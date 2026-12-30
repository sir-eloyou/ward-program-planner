import pathlib, shutil, re, hashlib, json, sys
R=pathlib.Path(sys.argv[1]);B=R/'base/candidate';C=R/'candidate';bp=json.loads((R/'base/compact-header-proof.json').read_text())
old=bp['revision'];new='ward-refresh-20261230-program-tabs-review-20'
assert old=='ward-refresh-20261230-compact-header-review-19'
for f,h in bp['files'].items():
 b=(B/f).read_bytes()
 if isinstance(h,str): assert (hashlib.sha1 if len(h)==40 else hashlib.sha256)(b).hexdigest()==h,f
 else:
  for k,v in h.items():
   if k.lower() in ['sha1','sha256']:assert getattr(hashlib,k.lower())(b).hexdigest()==v,f
shutil.copytree(B,C)
A='index-compact-header-ac0e18104495.js'
assert hashlib.sha256((B/'assets'/A).read_bytes()).hexdigest()=='22a68c44c05dec37a2a11eceffedf8f098d7f8f7d9f1a4e3b82b1427469ed6e3'
s=(B/'assets'/A).read_text()
def once(v,a,b):
 assert v.count(a)==1,(a,v.count(a));return v.replace(a,b)
# Keep numeric IDs and legacy share serializer unchanged. Program uses existing public Handout mode 2.
s=once(s,'tt=[`Script|Iskrip|Iskrip`,`Agenda`,`Handout|Polyeto|Handout`]','tt=[`Script|Iskrip|Iskrip`,`Internal agenda|Panloob na agenda|Internal nga agenda`,`Program|Programa|Programa`]')
s=once(s,'tt.slice(0,L?2:3).map((e,t)=>','(L?[0,1]:[0,2]).map(t=>[tt[t],t]).map(([e,t])=>')
s=once(s,'tt.map((label,mode)=>','[0,2].map(mode=>[tt[mode],mode]).map(([label,mode])=>')
s=once(s,'`Include in handout|Isama sa polyeto|Iapil sa handout`','`Include in public program|Isama sa pampublikong programa|Iapil sa publikong programa`')
s=once(s,'`Handout|Polyeto|Handout`,`Conductor’s script','`Program|Programa|Programa`,`Conductor’s script')
s=once(s,'[`Handout`,`Polyeto`,`Handout`,`Handout (Bikol draft)`]','[`Program`,`Programa`,`Programa`,`Program (Bikol draft)`]')
s=once(s,'+O(e,be)+(e.notes||""))','+O(e,be)+(R?"":e.notes||""))')
s=once(s,'["Fullscreen handout","Close","Zoom out","Fit","Zoom in","Handout preview"]','["Fullscreen program","Close","Zoom out","Fit","Zoom in","Program preview"]')
s=once(s,'["Buong screen na polyeto","Isara","Paliitin","Iakma","Palakihin","Preview ng polyeto"]','["Buong screen na programa","Isara","Paliitin","Iakma","Palakihin","Preview ng programa"]')
s=once(s,'["Tibuok screen nga handout","Sirado","Pagamya","Ipahaom","Padak-a","Handout preview"]','["Tibuok screen nga programa","Sirado","Pagamya","Ipahaom","Padak-a","Preview sa programa"]')
s=once(s,'["Bilog na screen na handout","Isara","Paliiton","Iangay","Padakuon","Handout preview"]','["Bilog na screen kan programa","Isara","Paliiton","Iangay","Padakuon","Preview kan programa"]')
s=once(s,'"Handout":"Handout","Add item"','"Handout":"Handout","Program":"Programa","Internal agenda":"Panloob na agenda","Include in public program":"Ikaiba sa programang ipamamahagi","Add item"')
chunks=['jspdf','html2canvas','index-es','purify'];oldchunks=[x+'-compact-header-ac0e18104495.js' for x in chunks];cb={n:(B/'assets'/n).read_bytes() for n in oldchunks};seed=hashlib.sha256(s.encode()+b''.join(cb.values())).hexdigest()[:12]
app='index-program-tabs-'+seed+'.js';ren={A:app,**{n:x+'-program-tabs-'+seed+'.js' for n,x in zip(oldchunks,chunks)}}
# Existing Script overlay had exactly-three-tabs guard; update only the count predicate.
overlay='ward-script-fullscreen-de21feb57ca1.js';script=(B/'assets'/overlay).read_text()
script=once(script,'list.length!==3||','list.length!==2||')
newscript='ward-script-fullscreen-'+hashlib.sha256(script.encode()).hexdigest()[:12]+'.js'
ren[overlay]=newscript;(C/'assets'/newscript).write_text(script)
def ret(v):
 for a,b in ren.items():v=v.replace(a,b)
 return v
(C/'assets'/app).write_text(ret(s))
for a,b in cb.items():(C/'assets'/ren[a]).write_text(ret(b.decode()))
idx=ret((B/'index.html').read_text().replace(old,new));idx=once(idx,'.preview-mode-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))','.preview-mode-tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))')
(C/'index.html').write_text(idx)
sw=ret((B/'sw.js').read_text().replace(old,new));m=re.search(r'const assets=(\[.*?\])\n',sw);assert m
a=json.loads(m.group(1));assert len(set(a))==len(a) and all((C/n.lstrip('/')).is_file() for n in a if n!='/')
(C/'sw.js').write_text(sw)
(C/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
for f in B.rglob('*'):
 if f.is_file() and f.relative_to(B).as_posix() not in ['index.html','sw.js','ward-release.json']:assert (C/f.relative_to(B)).read_bytes()==f.read_bytes(),f
changed=['index.html','sw.js','ward-release.json','assets/'+app]+['assets/'+ren[n] for n in oldchunks]+['assets/'+newscript]
(R/'program-tabs-proof.json').write_text(json.dumps({'base':old,'revision':new,'app':app,'changed':{n:hashlib.sha256((C/n).read_bytes()).hexdigest() for n in changed},'files':{f.relative_to(C).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in C.rglob('*') if f.is_file()}},indent=2)+'\n')
print('PASS exact compact graph, all prior files retained, new tabs and public-safe body',app)
