from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,base64,re
C=Path.cwd();R=C/'ward-central-bikol-review';P=R/'public'
sha1=lambda p:hashlib.sha1(p.read_bytes()).hexdigest()
oldmain=P/'assets/index-bikol-nav-2f6b5ad5eab7.js'
oldcounter=P/'assets/apk-download-counter-f2bc141dceed.js'
assert sha1(oldmain)=='9f44e35ff20fad4d4bff6eb95cad0afc39e66873'
assert sha1(oldcounter)=='05e3cc452478d2f1d86c0498f9bcef8563002ad9'
assert sha1(R/'api/apk-download-count.mjs')=='663eaccc1bfcb74ed12676e7742fb5652c871957'
for f,h in [('index.html','72f57f7127fb4cce7a8740ddd06eee986cef601a'),('sw.js','f2f93cb2462be347d8d163828e20b55dbbf78c47'),('ward-release.json','9a176857049f58860b22dcbb5453b5c11aa47baf')]:assert sha1(P/f)==h,f
def one(s,a,b):
 assert s.count(a)==1,(a[:150],s.count(a))
 return s.replace(a,b)
s=oldmain.read_text()
anchor='let ht=t.list.filter(e=>re===2?e.archived:!e.archived&&(re===0?e.day>=g()||!e.day:e.day<g()&&e.day)).sort((e,t)=>e.day.localeCompare(t.day)*(re===1?-1:1));'
assert s.count(anchor)==1
s=one(s,anchor,anchor+'\n'+(C/'qa/ward-program-views/views.js').read_text()+'\n')
old_calendar='n.jsxs(`button`,{className:`outline`,"aria-pressed":u===`week`,onClick:()=>p(u===`week`?``:`week`),children:[n.jsx(lt,{}),F(`Calendar|Kalendaryo|Kalendaryo`)]}),'
s=one(s,old_calendar,'')
s=one(s,'u===`week`&&n.jsx(va,{d:t,t:F,display:D,types:o,add:at,make:x,enter:it,date:g}),','wpControls(),')
s=one(s,'n.jsx(`h1`,{children:F(Ce[B])}),B===1','n.jsx(`h1`,{children:B===1?F(`My programs|Mga programa ko|Akong mga programa`):F(Ce[B])}),B===1')
s=one(s,'n.jsxs(`div`,{className:`bar heading`,children:[n.jsx(`h2`,{children:F(`My programs|Mga programa ko|Akong mga programa`)}),','B===0&&n.jsxs(`div`,{className:`bar heading`,children:[n.jsx(`h2`,{children:F(`My programs|Mga programa ko|Akong mga programa`)}),')
old_tabs='n.jsx(`div`,{className:`bar listTabs`,children:n.jsx(`div`,{className:`tabs`,children:[`Upcoming|Paparating|Umaabot`,`Past|Nakalipas|Milabay`,`Archived|Nakatago|Gitago`].map((e,t)=>n.jsx(`button`,{className:re===t?`on`:``,onClick:()=>ie(t),children:F(e)},t))})}),'
new_tabs='n.jsxs(`div`,{className:`bar listTabs wp-list-tabs`,children:[n.jsx(`div`,{className:`tabs`,children:[`Upcoming|Paparating|Umaabot`,`Past|Nakalipas|Milabay`,`Archived|Nakatago|Gitago`].map((label,idx)=>n.jsx(`button`,{className:re===idx?`on`:``,"aria-pressed":re===idx,onClick:()=>{ie(idx);wpSetPage(1);oe("")},children:F(label)},idx))}),n.jsxs("span",{className:"wp-count",role:"status",children:[wpResults.length," ",wpL("programs")]})]}),'
s=one(s,old_tabs,new_tabs)
begin=s.index('ht.length===0&&n.jsx(`div`,{className:`panel`,children:F(`No programs here yet.')
end=s.index(']}),B===3&&n.jsxs(`div`,{className:`panel settings`',begin)
assert 'ht.map(e=>' in s[begin:end] and 't.list=t.list.filter' in s[begin:end]
s=s[:begin]+'wpView==="calendar"?wpCalendar():n.jsxs(n.Fragment,{children:[wpResults.length===0?n.jsx("div",{className:"panel",children:wpQuery.trim()?wpL("empty"):F("No programs here yet.|Wala pang programa rito.|Wala pay programa dinhi.")}):n.jsx("div",{className:"wp-programs wp-"+wpView,children:wpResults.slice(wpStart,wpStart+wpSize).map(wpEntry)}),wpPagination()]})'+s[end:]
# Preserve the old immutable graph. Rename all reciprocal lazy chunks together:
# each imports the main module, and the main module lazy-imports each chunk.
revision_id=hashlib.sha256(s.encode()).hexdigest()[:12]
names=[oldmain.name,'index-es-bikol-nav-2f6b5ad5eab7.js','jspdf-bikol-nav-2f6b5ad5eab7.js','html2canvas-bikol-nav-2f6b5ad5eab7.js','purify-bikol-nav-2f6b5ad5eab7.js']
rename={name:name.replace('bikol-nav-2f6b5ad5eab7','program-views-'+revision_id) for name in names}
def rewrite(source):
 for before,after in rename.items():source=source.replace(before,after)
 return source
newchunks=[]
for name in names:
 f=P/'assets'/rename[name];source=s if name==oldmain.name else (P/'assets'/name).read_text()
 source=rewrite(source)
 assert all(before not in source for before in rename),f.name
 f.write_text(source)
 newchunks.append(f)
newmain=newchunks[0]
css=(C/'qa/ward-program-views/views.css').read_bytes()
newcss=P/'assets'/f'ward-program-views-{hashlib.sha256(css).hexdigest()[:12]}.css';newcss.write_bytes(css)
old_revision='ward-refresh-20261228-2';revision='ward-refresh-20261228-3'
for f in ['index.html','sw.js','ward-release.json']:(R/('before-'+f)).write_bytes((P/f).read_bytes())
html=(P/'index.html').read_text()
html=one(one(html,oldmain.name,newmain.name),old_revision,revision)
anchor='<link rel="stylesheet" crossorigin href="/assets/index-DF-UVCUi.css">'
assert html.count(anchor)==1
html=one(html,anchor,anchor+'\n<link rel="stylesheet" href="/assets/'+newcss.name+'">')
(P/'index.html').write_text(html)
sw=(P/'sw.js').read_text();sw=one(sw,old_revision,revision)
# Include new files in precache without dropping previously immutable reader URI.
for name in names:
 sw=one(sw,'"/assets/'+name+'"','"/assets/'+name+'","/assets/'+rename[name]+'"')
sw=one(sw,'"/assets/'+newmain.name+'"','"/assets/'+newmain.name+'","/assets/'+newcss.name+'"')
(P/'sw.js').write_text(sw)
(P/'ward-release.json').write_text(json.dumps({'revision':revision})+'\n')
paths=[P/'index.html',P/'sw.js',P/'ward-release.json',*newchunks,newcss]
rows=[{'file':str(f.relative_to(R)),'sha':sha1(f),'size':f.stat().st_size,'data':base64.b64encode(f.read_bytes()).decode()} for f in paths]
manifest={'scope':'review-only compact Programs List/Grid/search/pagination/full monthly calendar; exact v0.2.9 live source base and APK alias intact','baseDeployment':'dpl_AKDPUrYeFLcr5xa7QpXzApzotwT9','revision':revision,'main':newmain.name,'css':newcss.name,'files':[{k:v for k,v in row.items() if k!='data'} for row in rows]}
(C/'ward-program-views-vercel-files.json').write_text(json.dumps(rows,indent=2))
(R/'program-views-manifest.json').write_text(json.dumps(manifest,indent=2))
with ZipFile(C/'ward-program-views-only-overlay.zip','w',ZIP_DEFLATED) as z:
 for f in paths:z.write(f,str(f.relative_to(R)))
print(json.dumps(manifest,indent=2))
