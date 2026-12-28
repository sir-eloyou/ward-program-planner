"""Reconstruct only exact approved public source files and create a narrowly scoped review overlay."""
from pathlib import Path
import json,re,hashlib,base64,urllib.request,urllib.parse,zipfile
Q=Path('qa/ward-compact');O=Path('ward-compact-review');P=O/'public';P.mkdir(parents=True,exist_ok=True)
base='https://ward-program-planner.vercel.app/'
rows=json.loads((Q/'live-manifest.json').read_text())
overlays={r['file']:r for r in json.loads(Path('qa/ward-refresh/overlay.json').read_text())}
for row in rows:
 name=row['file']
 if name in overlays:
  data=base64.b64decode(overlays[name]['data'])
 elif name.startswith('public/'):
  url=base+urllib.parse.quote(name.removeprefix('public/'))
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WardPlannerReview-QA'}),timeout=30) as f:data=f.read()
 else:continue
 assert len(data)==row['size'] and hashlib.sha1(data).hexdigest()==row['sha'],name
 dest=O/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
old=P/'assets/index-bikol-nav-2f6b5ad5eab7.js'
assert hashlib.sha1(old.read_bytes()).hexdigest()=='9f44e35ff20fad4d4bff6eb95cad0afc39e66873'
s=old.read_text();i=s.index('function ga(');j=s.index('function va(',i)
s=s[:i]+(Q/'shared-functions.js').read_text()+s[j:]
oldinv='n.jsx(ga,{i:e,l:A,save:P,t:F},A)'
assert s.count(oldinv)==1
s=s.replace(oldinv,'n.jsx(ga,{i:e,l:A,programLanguage:Number.isInteger(I.programLanguage)?I.programLanguage:outputLocale("read"),save:P,t:F,manual:A===3?null:[st(e.num,A,`Hymn number|Bilang ng himno|Numero sa himno`,void 0,()=>e.stale=e.script.map(Boolean)),Ct(e)]},A)')
oldmanual='C(e.k)&&A!==3&&st(e.num,A,`Hymn number|Bilang ng himno|Numero sa himno`,void 0,()=>e.stale=e.script.map(Boolean)),((C(e.k)&&A!==3)||[1,4,7,8,13,15,16].includes(e.k))&&Ct(e),'
assert s.count(oldmanual)==1
s=s.replace(oldmanual,'[1,4,7,8,13,15,16].includes(e.k)&&!C(e.k)&&Ct(e),')
newname='index-compact-directory-hymn-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js'
(P/'assets'/newname).write_text(s)
c=(Q/'compact.css').read_text();cssname='ward-compact-'+hashlib.sha256(c.encode()).hexdigest()[:12]+'.css'
(P/'assets'/cssname).write_text(c)
oldmarker='ward-refresh-20261228-1';marker='ward-compact-review-20261228-1'
h=P/'index.html';html=h.read_text();assert oldmarker in html
(O/'before-index.html').write_text(html)
html=html.replace(oldmarker,marker).replace(old.name,newname)
style='<link rel="stylesheet" crossorigin href="/assets/index-DF-UVCUi.css">'
assert html.count(style)==1
html=html.replace(style,style+'\n<link rel="stylesheet" href="/assets/'+cssname+'">')
assert cssname in html
h.write_text(html)
sw=P/'sw.js';v=sw.read_text().replace(oldmarker,marker).replace(old.name,newname)
d=re.search(r'const assets=(\[.*?\])\n',v).group(1);assets=json.loads(d);assets.append('/assets/'+cssname)
sw.write_text(v.replace(d,json.dumps(assets,separators=(',',':'))))
(P/'ward-release.json').write_text(json.dumps({'revision':marker})+'\n')
changes=['public/index.html','public/sw.js','public/ward-release.json','public/assets/'+newname,'public/assets/'+cssname]
with zipfile.ZipFile(O/'Ward-Planner-Compact-Web-Review.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name in changes:z.write(O/name,name)
(O/'review-changes.json').write_text(json.dumps([{'file':name,'sha':hashlib.sha1((O/name).read_bytes()).hexdigest(),'size':(O/name).stat().st_size} for name in changes],indent=2))
print(newname,cssname,marker)
