from pathlib import Path
import hashlib,json,sys,shutil
from zipfile import ZipFile,ZIP_DEFLATED
base,out,proof=map(Path,sys.argv[1:]);proof.mkdir(parents=True,exist_ok=True)
oldrev='ward-refresh-20261229-home-only-8-review';newrev='ward-refresh-20261229-home-templates-9-review'
old='index-home-only-27514f37d46b.js';source=(base/'assets'/old).read_bytes()
assert hashlib.sha256(source).hexdigest()=='27514f37d46bd888c29ab0fccce2f18139a8ef9f8be192dc929343d4cd51fbf1'
assert json.loads((base/'ward-release.json').read_text())['revision']==oldrev
shutil.copytree(base,out)
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
s=source.decode()
s=once(s,'wpNavOrder=[0,1,2,4,3],wpNavIcons=[ir,gn,sr,aa,mi]','wpNavOrder=[0,1,4,3],wpNavIcons=[ir,gn,aa,mi]')
s=once(s,'wpNavOrder.slice(0,4)','wpNavOrder.slice(0,3)')
s=once(s,'[previewDesign,setPreviewDesign]=e.useState(!1);function P()', '[previewDesign,setPreviewDesign]=e.useState(!1),[wpTemplateFocus,wpSetTemplateFocus]=e.useState(!1);e.useEffect(()=>{if(E===`home`&&wpTemplateFocus){document.getElementById("wp-home-templates")?.scrollIntoView({block:"start"});wpSetTemplateFocus(!1)}},[E,wpTemplateFocus]);function P()')
s=once(s,'function nt(e){_(!1),ee(e),oe(``),setPreviewDesign(!1),window.scrollTo(0,0)}','function nt(e){const templates=e===`templates`;_(!1),ee(templates?`home`:e),oe(``),setPreviewDesign(!1),wpSetTemplateFocus(templates),window.scrollTo(0,0)}')
s=once(s,'B===0&&n.jsxs(n.Fragment,{children:[n.jsxs(`div`,{className:`bar heading`,children:[n.jsx(`h2`,{children:F(`Quick start|Mabilis na simula|Daling pagsugod`)}),n.jsxs(`button`,{className:`link`,onClick:()=>nt(`templates`),children:[F(`View all templates|Lahat ng template|Tanang template`),n.jsx(yt,{})]})]}),mt()]}),B===2&&n.jsxs(n.Fragment,{children:[mt(!0),t.templates.map((e,r)=>n.jsxs(`div`,{className:`panel bar`,children:[n.jsx(`button`,{onClick:()=>ot(e),children:e.title}),n.jsx(`button`,{onClick:()=>{confirm(F(Ee[3])+`?`)&&(t.templates.splice(r,1),P())},children:n.jsx(Ei,{})})]},r))]})','B===0&&n.jsxs(`section`,{id:"wp-home-templates",children:[n.jsx(`div`,{className:`bar heading`,children:n.jsx(`h2`,{children:F(`Quick start|Mabilis na simula|Daling pagsugod`)})}),mt(!0),t.templates.length>0&&n.jsxs(n.Fragment,{children:[n.jsx(`div`,{className:`bar heading`,children:n.jsx(`h2`,{children:F(`Saved templates|Mga na-save na template|Mga gitipig nga template`)})}),t.templates.map((e,r)=>n.jsxs(`div`,{className:`panel bar`,children:[n.jsx(`button`,{onClick:()=>ot(e),children:e.title}),n.jsx(`button`,{"aria-label":F(Ee[3])+" "+e.title,onClick:()=>{confirm(F(Ee[3])+`?`)&&(t.templates.splice(r,1),P())},children:n.jsx(Ei,{})})]},r))]})]})')
asset='index-home-templates-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js';(out/'assets'/asset).write_text(s)
for p in [out/'index.html',out/'sw.js']:p.write_text(once(once(p.read_text(),old,asset),oldrev,newrev))
(out/'ward-release.json').write_text(json.dumps({'revision':newrev})+'\n')
files=['index.html','sw.js','ward-release.json','assets/'+asset]
for f in base.rglob('*'):
 if f.is_file() and str(f.relative_to(base)) not in files: assert (out/f.relative_to(base)).read_bytes()==f.read_bytes()
with ZipFile(proof/'Ward-web-home-templates-overlay.zip','w',ZIP_DEFLATED) as z:
 for f in files:z.write(out/f,'public/'+f)
(proof/'home-templates-proof.json').write_text(json.dumps({'scope':'review-only','baseRevision':oldrev,'revision':newrev,'baseAssetSha256':hashlib.sha256(source).hexdigest(),'files':{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in files}},indent=2)+'\n')
print('Built exact review candidate',asset)
