from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib,re
ROOT=Path.cwd();OUT=ROOT/'ward-central-bikol-review';PUBLIC=OUT/'public'
prior=json.loads((OUT/'review-manifest.json').read_text())
assert prior['revision']=='41bc7ba8b3f0'
oldrev=prior['revision']
MAIN='index-bikol-refined-'+oldrev+'.js'
old=(PUBLIC/'assets'/MAIN).read_text()
modified=old
def one(a,b):
 global modified
 assert modified.count(a)==1,(a,modified.count(a))
 modified=modified.replace(a,b)
# Compact option values, without changing saved locale ids or default logic.
one('function ct(e,i){return','function ct(e,i,compact=false){return')
one('children:[F(i),n.jsx(\u0060select\u0060,{value:I&&','children:[F(i),n.jsx(\u0060select\u0060,{"aria-label":compact?F("Language|Wika|Pinulongan"):undefined,value:I&&')
one('children:r.map((e,t)=>n.jsx(\u0060option\u0060,{value:t,children:e},e))})]})}let ut','children:r.map((e,t)=>n.jsx(\u0060option\u0060,{value:t,children:compact&&t===3?"Bikol":e},e))})]})}let ut')
# All actions keep their real original functions. Preview moves Share and
# Print from the top heading into the single toolbar; Edit retains its actions.
one('[_e,ve]=e.useState(!1);function P()','[_e,ve]=e.useState(!1),[previewDesign,setPreviewDesign]=e.useState(!1);function P()')
one('children:[n.jsx(_i,{}),an]}),_t?n.jsxs','children:[n.jsx(_i,{}),an]}),_t?n.jsxs') if False else None
one('children:[n.jsxs(\u0060button\u0060,{className:\u0060outline\u0060,onClick:()=>V(I),children:[n.jsx(_i,{}),an]}),_t?n.jsxs','children:[_t&&n.jsxs(\u0060button\u0060,{className:\u0060outline\u0060,onClick:()=>V(I),children:[n.jsx(_i,{}),an]}),_t?n.jsxs')
one('}):n.jsxs(\u0060button\u0060,{className:\u0060outline\u0060,onClick:()=>window.print(),children:[n.jsx(ai,{}),F(\u0060Print / PDF|I-print / PDF|I-print / PDF\u0060)]}),n.jsxs','}):null,n.jsxs')
one('className:ge?\u0060half\u0060:\u0060\u0060,children:[n.jsx(v,{program:I})','className:ge&&(!ye||R)?\u0060half\u0060:\u0060\u0060,children:[n.jsx(v,{program:I})')
# The existing paper choices remain exact; only their visual container changes.
start=modified.index('ye&&n.jsxs(\u0060div\u0060,{className:\u0060preview\u0060')
end=modified.index(',L&&n.jsxs(\u0060div\u0060,{className:\u0060live ',start)
old_preview=modified[start:end]
choice_start=old_preview.index('...[\u0060frame\u0060,\u0060mark\u0060]')
choice_end=old_preview.index(']}),n.jsx(\u0060style\u0060',choice_start)
choices=old_preview[choice_start:choice_end]
new_preview='''ye&&n.jsxs("div",{className:"preview preview-layout",children:[
 n.jsxs("div",{className:"preview-control-card controls",children:[
  n.jsx("h3",{className:"preview-control-title",children:F("Preview controls|Mga kontrol ng preview|Mga kontrol sa preview")}),
  n.jsx("div",{className:"preview-mode-tabs",children:tt.map((label,mode)=>n.jsx("button",{className:se===mode?"on":"","aria-pressed":se===mode,onClick:()=>ce(mode),children:F(label)},mode))}),
  n.jsxs("div",{className:"preview-toolbar"+(R?" preview-handout-toolbar":""),children:[
   ct(R?"print":"read","",true),
   R&&n.jsxs("select",{"aria-label":F("Paper size|Laki ng papel|Gidak-on sa papel"),value:j,onChange:event=>M(event.target.value),children:[n.jsx("option",{children:"A4"}),n.jsx("option",{children:"Letter"})]}),
   R&&n.jsxs("label",{className:"preview-half",children:[n.jsx("input",{type:"checkbox","aria-label":F("Half page|Kalahating pahina|Katunga sa panid"),checked:ge,onChange:()=>N(!ge)}),"½ ",F("page|pahina|panid")]}),
   n.jsxs("button",{className:"preview-share",onClick:()=>V(I),children:[n.jsx(_i,{}),an]}),
   n.jsxs("button",{className:"preview-print",onClick:()=>window.print(),children:[n.jsx(ai,{}),F("Print / PDF|I-print / PDF|I-print / PDF")]}),
   R&&n.jsx("button",{className:"preview-design","aria-expanded":previewDesign,"aria-controls":"preview-design-options",onClick:()=>setPreviewDesign(!previewDesign),children:F("Design|Disenyo|Disenyo")})
  ]}),
  R&&previewDesign&&n.jsxs("div",{id:"preview-design-options",className:"paper-options preview-design-options",children:['''+choices+''']}),
  vt.some(wt)&&n.jsx("strong",{className:"preview-translation-alert",children:F(Et)})
 ]}),
 n.jsx("style",{children:"@page{size:"+(R?j:"A4")+(R&&ge?" landscape":" portrait")+";margin:10mm}"}),on()
]})'''
modified=modified[:start]+new_preview+modified[end:]
# Three shorter toolbar controls' labels are part of the same localized UI.
one('"Fast & Testimony":','"Preview controls":"Mga kontrol sa preview","Paper size":"Sukat kan papel","Half page":"Kabanga kan pahina","Design":"Disenyo","Fast & Testimony":')
sha=lambda b:hashlib.sha256(b).hexdigest()
rev=sha(modified.encode())[:12]
mapping={MAIN:'index-bikol-preview-'+rev+'.js'}
for k in ('jspdf','html2canvas','index-es','purify'):
 mapping[k+'-bikol-refined-'+oldrev+'.js']=k+'-bikol-preview-'+rev+'.js'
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
(OUT/'before-design-index.html').write_text(html)
style='<style id="ward-preview-design-a">'+"\n@media screen{\n #root .preview.preview-layout{width:100%;max-width:1140px;margin:0 auto;display:grid;gap:16px;align-items:start;min-width:0}\n #root .preview-layout .preview-control-card{margin:0;padding:12px;border:1px solid #bfd0dc;border-radius:14px;background:#fff;min-width:0;box-shadow:0 3px 12px #223e5210}\n #root .preview-control-card .preview-control-title{font-size:.83rem;font-weight:700;color:#466077;margin:0 0 8px;letter-spacing:.025em}\n #root .preview-control-card .preview-mode-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;border:1px solid #bfd0dc;background:#f5f8fa;border-radius:10px;padding:4px;margin:0 0 10px}\n #root .preview-mode-tabs button{width:100%;min-width:0;min-height:44px;white-space:normal;overflow-wrap:anywhere;padding:6px 3px;font:inherit;font-weight:600;text-align:center;line-height:1.18;border:0;border-radius:7px;background:transparent;color:#466077;display:flex;justify-content:center}\n #root .preview-mode-tabs button.on{background:#1b5575;color:#fff}\n #root .preview-control-card .preview-toolbar{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;align-items:stretch}\n #root .preview-toolbar>button,#root .preview-toolbar>.preview-half,#root .preview-toolbar>select,#root .preview-toolbar>.select select{box-sizing:border-box;width:100%;min-width:0;min-height:44px;height:100%;padding:7px 5px;margin:0;border:1px solid #bfd0dc;border-radius:8px;background:#fff;color:#173852;line-height:1.18;font-size:clamp(11px,3.1vw,14px);font-weight:600;white-space:normal;overflow-wrap:anywhere;text-align:center;justify-content:center;gap:4px}\n #root .preview-toolbar>label.select{min-width:0;min-height:44px;margin:0;display:block;width:100%}\n #root .preview-toolbar>label.select select,#root .preview-toolbar>select{font-size:clamp(11px,3.1vw,14px);appearance:auto;padding:7px 3px}\n #root .preview-toolbar .preview-half{display:flex;align-items:center;justify-content:center;flex-wrap:wrap}\n #root .preview-half input{flex:none;appearance:none;width:28px;height:16px;min-height:0;margin:0;border:1px solid #8ca4b3;border-radius:20px;background:#dce6ec;position:relative;cursor:pointer}\n #root .preview-half input:checked{background:#1b5575;border-color:#1b5575}\n #root .preview-half input:before{content:\"\";width:12px;height:12px;position:absolute;left:1px;top:1px;border-radius:50%;background:#fff;box-shadow:0 1px 3px #17385255}\n #root .preview-half input:checked:before{left:13px}\n #root .preview-toolbar>button svg{width:17px;height:17px;flex:0 0 17px}\n #root .preview-toolbar>button.preview-print{background:#1b5575;color:white;border-color:#1b5575}\n #root .preview-control-card button:focus-visible,#root .preview-control-card select:focus-visible,#root .preview-half input:focus-visible{outline:3px solid #c89d55;outline-offset:2px}\n #root .preview-control-card .paper-options.preview-design-options{margin:10px 0 0;padding:8px;background:#f5f8fa;border:1px solid #bfd0dc;border-radius:8px;max-width:100%;overflow:hidden}\n #root .preview-control-card .preview-translation-alert{display:block;margin:8px 0 0;overflow-wrap:anywhere;font-size:.85rem}\n #root .preview-layout>article{margin:0 auto;min-width:0;max-width:760px;width:100%}\n #root .preview-layout>article.half{width:100%;max-width:430px}\n @media(min-width:680px) and (max-width:1049px){#root .preview-toolbar.preview-handout-toolbar{grid-template-columns:repeat(6,minmax(0,1fr))}}\n @media(min-width:1050px){\n  #root .preview.preview-layout{grid-template-columns:minmax(260px,320px) minmax(0,1fr);gap:24px}\n  #root .preview-control-card .preview-toolbar{grid-template-columns:repeat(2,minmax(0,1fr))}\n  #root .preview-toolbar>label.select,#root .preview-toolbar>.preview-design{grid-column:1/-1}\n  #root .preview-layout>article{justify-self:center}\n  #root .preview-control-card .preview-control-title{font-size:.95rem}\n }\n}\n@media print{\n #root .preview-layout{display:block!important;width:100%;max-width:none}\n #root .preview-control-card{display:none!important}\n}\n"+'</style>'
assert '<div id="root"></div>' in html
(PUBLIC/'index.html').write_text(retarget(html).replace('<div id="root"></div>',style+'<div id="root"></div>'))
(PUBLIC/'sw.js').write_text(retarget(sw).replace('ward-bikol-refined-'+oldrev,'ward-bikol-preview-'+rev))
files=[PUBLIC/'index.html',PUBLIC/'sw.js']+files
m=dict(prior)
m.update({'revision':rev,'baseBikolRevision':oldrev,'scope':'Combined vetted Bikol locale + Preview Design A review only','changed':{str(f.relative_to(OUT)):sha(f.read_bytes()) for f in files}})
(OUT/'preview-design-manifest.json').write_text(json.dumps(m,indent=2,ensure_ascii=False))
with ZipFile(ROOT/'ward-bikol-preview-design-review-patch.zip','w',ZIP_DEFLATED) as z:
 for f in files:z.write(f,str(f.relative_to(OUT)))
 z.write(OUT/'preview-design-manifest.json','preview-design-manifest.json')
print(json.dumps(m,indent=2))
