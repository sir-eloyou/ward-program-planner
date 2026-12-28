from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
ROOT=Path.cwd();OUT=ROOT/'ward-central-bikol-review';PUBLIC=OUT/'public'
prev=json.loads((OUT/'preview-design-manifest.json').read_text())
assert prev['scope']=='Combined vetted Bikol locale + Preview Design A review only'
oldrev=prev['revision'];MAIN='index-bikol-preview-'+oldrev+'.js'
modified=(PUBLIC/'assets'/MAIN).read_text()
start=modified.index('ht.length>0&&n.jsxs(\u0060div\u0060,{className:\u0060panel attendance-overview\u0060')
end=modified.index(',ht.length===0&&',start)
old=modified[start:end]
assert 'ht.reduce((sum,p)=>sum+(attendanceValue(p)??0),0)' in old
assert 'ht.filter(p=>attendanceValue(p)!==null).length' in old
new='''ht.length>0&&(()=>{const recorded=ht.filter(program=>attendanceValue(program)!==null).length,total=ht.reduce((sum,program)=>sum+(attendanceValue(program)??0),0);return n.jsxs("div",{className:"panel attendance-overview attendance-highlight",children:[
 n.jsxs("div",{className:"attendance-total-tile",children:[
  n.jsxs("div",{className:"attendance-heading",children:[n.jsx(aa,{"aria-hidden":true}),F("Attendance summary|Buod ng dumalo|Sumada sa mitambong")]}),
  n.jsxs("div",{className:"attendance-total-line",children:[n.jsx("strong",{"data-attendance-total":true,children:total}),n.jsx("span",{children:F("Total attendances|Kabuuang pagdalo|Kinatibuk-ang pagtambong")})]})
 ]}),
 n.jsxs("div",{className:"attendance-recorded-tile",children:[
  n.jsxs("div",{className:"attendance-recorded-line",children:[n.jsx("span",{children:F("Programs recorded|Mga programang naitala|Mga programang natala")}),n.jsxs("strong",{"data-attendance-recorded":true,children:[recorded," ",F("of|sa|sa")," ",ht.length]})]}),
  n.jsx("div",{className:"attendance-progress-track",role:"progressbar","aria-label":F("Programs recorded|Mga programang naitala|Mga programang natala"),"aria-valuemin":0,"aria-valuemax":ht.length,"aria-valuenow":recorded,children:n.jsx("div",{className:"attendance-progress-fill",style:{width:recorded/ht.length*100+"%"}})}),
  n.jsx("span",{className:"attendance-recorded-note",children:F(recorded===0?"No programs recorded yet|Wala pang programang naitala|Wala pay programang natala":recorded===ht.length?"All programs recorded|Naitala na ang lahat ng programa|Natala na ang tanang programa":"Some programs still need a count|May mga programa pang kailangang bilangin|Adunay mga programa pang ihapon")})
 ]})
]})})()'''
modified=modified[:start]+new+modified[end:]
# Use the same explicit Bikol date vocabulary for the existing list card.
for old,new in [('e.day&&r.toLocaleString(i[t.ui],{month:`short`})','e.day&&(t.ui===3?(gt(e,3).split(" ")[2]||"").slice(0,3):r.toLocaleString(i[t.ui],{month:`short`}))'),('e.day&&r.toLocaleString(i[t.ui],{weekday:`long`})','e.day&&(t.ui===3?gt(e,3).split(",")[0]:r.toLocaleString(i[t.ui],{weekday:`long`}))')]:
 assert modified.count(old)==1,(old,modified.count(old))
 modified=modified.replace(old,new)
needle='"Preview controls":'
assert modified.count(needle)==1
modified=modified.replace(needle,'"Programs recorded":"Mga programang narehistro","No programs recorded yet":"Mayo pang narehistro na programa","All programs recorded":"Narehistro na an gabos na programa","Some programs still need a count":"May mga programa pang kaipuhan bilangon","of":"sa",'+needle)
sha=lambda b:hashlib.sha256(b).hexdigest()
rev=sha((modified+'attendance-highlight-contrast-v3').encode())[:12]
mapping={MAIN:'index-bikol-planner-'+rev+'.js'}
for k in ('jspdf','html2canvas','index-es','purify'):
 mapping[k+'-bikol-preview-'+oldrev+'.js']=k+'-bikol-planner-'+rev+'.js'
def retarget(s):
 for a,b in mapping.items():s=s.replace(a,b)
 return s
files=[]
for before,after in mapping.items():
 source=modified if before==MAIN else (PUBLIC/'assets'/before).read_text()
 output=retarget(source)
 assert not any(k in output for k in mapping)
 f=PUBLIC/'assets'/after;f.write_text(output);files.append(f)
html=(PUBLIC/'index.html').read_text();sw=(PUBLIC/'sw.js').read_text()
(OUT/'before-attendance-index.html').write_text(html)
style='<style id="ward-attendance-highlight-a">'+"\n@media screen{\n #root .panel.attendance-overview.attendance-highlight{display:grid;grid-template-columns:minmax(0,1fr);gap:12px;padding:8px;border:1px solid #bfd0dc;border-radius:14px;box-shadow:0 3px 12px #203b4e0a;max-width:100%;overflow-wrap:anywhere}\n #root .attendance-highlight .attendance-total-tile{min-width:0;padding:14px 16px;border-radius:11px;background:#143651;color:#fff;display:flex;flex-direction:column;align-items:flex-start;gap:4px}\n #root .attendance-highlight .attendance-heading{display:flex;align-items:center;gap:9px;color:#fff;font-size:14px;font-weight:700}\n #root .attendance-heading svg{height:23px;width:23px;flex:none;color:#e9c985}\n #root .attendance-highlight .attendance-total-line{display:flex;align-items:baseline;flex-wrap:wrap;gap:10px;min-width:0}\n #root .attendance-total-line strong{font-size:clamp(42px,10vw,52px);line-height:1.05;color:#fff;font-weight:700;letter-spacing:-1px;display:inline;background:transparent;padding:0}\n #root .attendance-total-line span{color:#d3e4ef;font-size:14px;font-weight:600}\n #root .attendance-highlight .attendance-recorded-tile{display:flex;flex-direction:column;justify-content:center;min-width:0;gap:8px;padding:4px 9px 8px}\n #root .attendance-recorded-line{display:flex;align-items:center;justify-content:space-between;gap:10px;color:#173852;font-size:14px;font-weight:700;min-width:0}\n #root .attendance-recorded-line strong{display:inline;color:#245e7c;white-space:nowrap;flex:none;background:transparent;padding:0}\n #root .attendance-progress-track{height:8px;border-radius:8px;background:#d8e5eb;width:100%;overflow:hidden;min-width:0}\n #root .attendance-progress-fill{height:100%;background:#1b5575;border-radius:8px}\n #root .attendance-recorded-note{color:#527085;font-size:12px}\n html[lang=bik] #root .entry .buttons{align-items:stretch}\n html[lang=bik] #root .entry .buttons button{white-space:normal;overflow-wrap:anywhere;min-width:0;min-height:44px;height:auto;line-height:1.18;text-align:center;gap:4px}\n html[lang=bik] #root .entry .buttons button svg{width:16px;height:16px;flex:0 0 16px}\n @media(min-width:680px){\n  #root .panel.attendance-overview.attendance-highlight{grid-template-columns:minmax(0,42%) minmax(0,1fr);gap:16px;align-items:stretch}\n  #root .attendance-highlight .attendance-total-tile{padding:16px 20px;justify-content:center}\n  #root .attendance-highlight .attendance-recorded-tile{padding:12px 20px 12px 4px}\n  #root .attendance-recorded-line{font-size:16px}\n  #root .attendance-recorded-line strong{font-size:20px}\n }\n}\n@media print{#root .attendance-highlight{display:none!important}}\n"+'</style>'
assert '<div id="root"></div>' in html
(PUBLIC/'index.html').write_text(retarget(html).replace('<div id="root"></div>',style+'<div id="root"></div>'))
(PUBLIC/'sw.js').write_text(retarget(sw).replace('ward-bikol-preview-'+oldrev,'ward-bikol-planner-'+rev))
files=[PUBLIC/'index.html',PUBLIC/'sw.js']+files
m=dict(prev)
m.update({'revision':rev,'baseIncludePreview':oldrev,'scope':'Combined review only: Central Bikol + Preview A + Attendance A','changed':{str(f.relative_to(OUT)):sha(f.read_bytes()) for f in files}})
(OUT/'planner-review-manifest.json').write_text(json.dumps(m,indent=2,ensure_ascii=False))
with ZipFile(ROOT/'ward-v027-planner-combined-review-patch.zip','w',ZIP_DEFLATED) as z:
 for f in files:z.write(f,str(f.relative_to(OUT)))
 z.write(OUT/'planner-review-manifest.json','planner-review-manifest.json')
print(json.dumps(m,indent=2))
