"""Review only: extend current exact static web candidate, retain existing assets."""
import hashlib,json,pathlib,re,shutil,sys
P=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
src=P/'base/candidate';dest=P/'candidate';shutil.copytree(src,dest)
old='ward-refresh-20261230-header-preview-parity-review-23'
rev='ward-refresh-20261230-six-typefaces-review'
assert json.loads((src/'ward-release.json').read_text())['revision']==old
proof=json.loads((P/'base/header-parity-proof.json').read_text())['files']
for name,digest in proof.items():assert hashlib.sha256((src/name).read_bytes()).hexdigest()==digest,name
fontdir=P/'fonts'
manifest=json.loads((fontdir/'extra-paper-font-manifest.json').read_text())
licenses=json.loads((fontdir/'extra-paper-font-licenses.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
assets=dest/'assets';urls={};new=[]
for alias,face in manifest.items():
 b=(fontdir/face['file']).read_bytes();assert sha(b)==face['sha256']
 name='ward-'+alias.lower()+'-'+sha(b)[:12]+'.ttf';(assets/name).write_bytes(b)
 urls[alias]='/assets/'+name;new.append(name)
for slug,notice in licenses.items():
 b=notice.encode();name='ward-font-'+slug+'-'+sha(b)[:12]+'-OFL.txt';(assets/name).write_bytes(b);new.append(name)
def replace_one(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,b,1)
css='\n'.join('@font-face{font-family:'+face['family']+';src:url("'+urls[alias]+'") format("truetype");font-weight:'+str(face['weight'])+';font-style:normal;font-display:block;}' for alias,face in manifest.items())+'\n'
css+="""
.ward-paper-modern .paper-type-3 .paper-church-line{font-family:WardElegant,Georgia,serif;font-weight:500}
.ward-paper-modern .paper-type-3 .paper-church-line.line-2,.ward-paper-modern .paper-type-3 .paper-ward-name,.ward-paper-modern .paper-type-3 .paper-actual-title{font-family:WardElegant,Georgia,serif;font-weight:600}
.ward-paper-modern .paper-type-4 .paper-church-line,.ward-paper-modern .paper-type-4 .paper-stake-name,.ward-paper-modern .paper-type-4 .paper-date-meta{font-family:WardReadable,Georgia,serif;font-weight:400}
.ward-paper-modern .paper-type-4 .paper-church-line.line-2,.ward-paper-modern .paper-type-4 .paper-ward-name,.ward-paper-modern .paper-type-4 .paper-actual-title{font-family:WardReadable,Georgia,serif;font-weight:700}
.ward-paper-modern .paper-type-5 .paper-church-line{font-family:WardGeometric,Arial,sans-serif;font-weight:500}
.ward-paper-modern .paper-type-5 .paper-church-line.line-2,.ward-paper-modern .paper-type-5 .paper-ward-name,.ward-paper-modern .paper-type-5 .paper-actual-title{font-family:WardGeometric,Arial,sans-serif;font-weight:700}
.ward-paper-modern .paper-type-5 .paper-stake-name,.ward-paper-modern .paper-type-5 .paper-date-meta{font-family:WardGeometric,Arial,sans-serif;font-weight:400}
.ward-paper-modern.ward-paper-type-3 .ward-paper-body,.ward-paper-modern.ward-paper-type-3 .ward-paper-body :where(section,p,div,a){font-family:"Source Sans 3 Variable",Arial,sans-serif;font-weight:400}
.ward-paper-modern.ward-paper-type-4 .ward-paper-body,.ward-paper-modern.ward-paper-type-4 .ward-paper-body :where(section,p,div,a){font-family:WardReadable,Georgia,serif;font-weight:400}
.ward-paper-modern.ward-paper-type-5 .ward-paper-body,.ward-paper-modern.ward-paper-type-5 .ward-paper-body :where(section,p,div,a){font-family:WardGeometric,Arial,sans-serif;font-weight:400}
.ward-paper-modern.ward-paper-type-3 .ward-paper-body b,.ward-paper-modern.ward-paper-type-4 .ward-paper-body b,.ward-paper-modern.ward-paper-type-5 .ward-paper-body b{font-family:inherit;font-weight:700}
.ward-compact-picker .paper-mini-type.type-3{font-family:WardElegant,Georgia,serif;font-weight:600}
.ward-compact-picker .paper-mini-type.type-4{font-family:WardReadable,Georgia,serif;font-weight:700}
.ward-compact-picker .paper-mini-type.type-5{font-family:WardGeometric,Arial,sans-serif;font-weight:700}
.ward-compact-picker .ward-font-license{font-size:12px;line-height:1.4;display:flex;gap:9px;flex-wrap:wrap;padding:4px;color:inherit}
.ward-compact-picker .ward-font-license a{text-decoration:underline;color:inherit}
"""
css_b=css.encode();css_name='ward-extra-typefaces-'+sha(css_b)[:12]+'.css';(assets/css_name).write_bytes(css_b);new.append(css_name)
old_suffix='analytics-f78818e0e830.js';main=(src/'assets'/('index-'+old_suffix)).read_text()
main=replace_one(main,'const typographyOptions=["Classic Serif","Modern Sans","Editorial"];','const typographyOptions=["Classic Serif","Modern Sans","Editorial","Elegant Garamond","Classic Baskerville","Geometric Montserrat"];')
main=replace_one(main,'function wardPaperClass(program){return wardPaperModern(program)?" ward-paper-modern ward-paper-frame-"+Paper.styleOf(program).frame:""}','function wardPaperClass(program){const s=Paper.styleOf(program);return wardPaperModern(program)?" ward-paper-modern ward-paper-frame-"+s.frame+(s.header&&s.typography>=3?" ward-paper-type-"+s.typography:""):""}')
main=replace_one(main,'children:[paperDesignButton(),ct(R?','children:[R&&paperDesignButton(),ct(R?')
main=replace_one(main,'_t&&paperDesignOptions()]}),','_t&&R&&paperDesignOptions()]}),')
main=replace_one(main,'   paperDesignButton()\n','   R&&paperDesignButton()\n')
main=replace_one(main,'  paperDesignOptions(),\n','  R&&paperDesignOptions(),\n')
# Keep saved state and existing Script output; only new Program font choices extend PDF writer.
main=replace_one(main,'async function wardPaperPdf(doc){\n const fontFiles=','async function wardPaperPdf(doc){\n const style=Paper.styleOf(doc),useExtra=style.header&&style.typography>=3,extraUrls='+json.dumps(urls,separators=(',',':'))+';\n const typeMap={3:["WardElegantSemibold","WardElegantMedium","WardSans","WardBold","WardSans"],4:["WardReadableBold","WardReadableRegular","WardReadableRegular","WardReadableBold","WardReadableRegular"],5:["WardGeometricBold","WardGeometricMedium","WardGeometricRegular","WardGeometricBold","WardGeometricRegular"]};\n const ext=useExtra?typeMap[style.typography]:null;\n const fontFiles=')
main=replace_one(main,'["WardBold","/assets/ward-type-bold-5657e4ac5604.ttf"]];','["WardBold","/assets/ward-type-bold-5657e4ac5604.ttf"],...Array.from(new Set(ext||[])).filter(n=>extraUrls[n]).map(n=>[n,extraUrls[n]])];')
main=replace_one(main,'const style=Paper.styleOf(doc),info=wardShareInfo(doc),','const info=wardShareInfo(doc),')
main=replace_one(main,'const titleFont=style.typography===1?"WardBold":"WardLora",outerFont=style.typography===2?"WardLora":style.typography===1?"WardSans":"WardSemi";','const titleFont=ext?ext[0]:style.typography===1?"WardBold":"WardLora",outerFont=ext?ext[1]:style.typography===2?"WardLora":style.typography===1?"WardSans":"WardSemi",bodyFont=ext?ext[2]:"Meeting",bodyBold=ext?ext[3]:"Meeting",metaFont=ext?ext[4]:"WardSans";')
main=replace_one(main,'width,align,"WardSans")}\n function writeMeta','width,align,metaFont)}\n function writeMeta')
main=replace_one(main,'width,align,"WardSans")}\n function header','width,align,metaFont)}\n function header')
main=replace_one(main,'pdf.setFont("Meeting").setFontSize(10.5);const a=pdf.splitTextToSize(label,colWidth),b=pdf.splitTextToSize(value,colWidth);\n  return {lines:[...a.map(text=>({text,color:"#245472"})),...b.map(text=>({text,color:"#172b3d"}))]};','const choose=(text,font)=>/^[\\u0000-\\u024f\\u2000-\\u206f]*$/.test(text)?font:"Meeting",lf=choose(label,bodyBold),vf=choose(value,bodyFont);pdf.setFont(lf).setFontSize(10.5);const a=pdf.splitTextToSize(label,colWidth);pdf.setFont(vf);const b=pdf.splitTextToSize(value,colWidth);\n  return {lines:[...a.map(text=>({text,color:"#245472",font:lf})),...b.map(text=>({text,color:"#172b3d",font:vf}))]};')
main=replace_one(main,'pdf.setFont("Meeting").setFontSize(10.5).setTextColor(line.color);','pdf.setFont(line.font).setFontSize(10.5).setTextColor(line.color);')
# Small local license links in the typography selector, not in paper output.
lic=[x for x in new if x.endswith('-OFL.txt')]
lic_links=[['Cormorant Garamond','/assets/'+next(x for x in lic if 'cormorantgaramond' in x)],['Libre Baskerville','/assets/'+next(x for x in lic if 'librebaskerville' in x)],['Montserrat','/assets/'+next(x for x in lic if 'montserrat' in x)]]
main=replace_one(main,'  tab===\"columns\"&&j.jsx(\"small\",','  tab===\"typography\"&&j.jsxs(\"div\",{className:\"ward-font-license\",children:[j.jsx(\"span\",{children:\"Open-source font licenses:\"}),...'+json.dumps(lic_links,separators=(',',':'))+'.map(([label,href])=>j.jsx(\"a\",{href,target:\"_blank\",rel:\"noopener\",children:label},label))]}),\n  tab===\"columns\"&&j.jsx(\"small\",')
# Immutable full module graph and unchanged historical assets.
suffix='six-typefaces-'+sha(main.encode())[:12]+'.js'
prefixes=['index','index-es','html2canvas','jspdf','purify']
for pre in prefixes:
 source=main if pre=='index' else (src/'assets'/(pre+'-'+old_suffix)).read_text()
 name=pre+'-'+suffix;data=source.replace(old_suffix,suffix).encode();(assets/name).write_bytes(data);new.append(name)
index=(src/'index.html').read_text().replace(old,rev).replace(old_suffix,suffix)
index=replace_one(index,'</html>','<link rel="stylesheet" href="/assets/'+css_name+'">\n</html>')
(dest/'index.html').write_text(index)
sw=(src/'sw.js').read_text().replace(old,rev).replace(old_suffix,suffix)
sw=replace_one(sw,'const assets=[','const assets=['+','.join(json.dumps('/assets/'+n) for n in new if not n.endswith('.js'))+',')
(dest/'sw.js').write_text(sw);(dest/'ward-release.json').write_text(json.dumps({'revision':rev})+'\n')
allfiles={str(x.relative_to(dest)):sha(x.read_bytes()) for x in dest.rglob('*') if x.is_file()}
assert all(allfiles[n]==v for n,v in proof.items() if n not in {'index.html','sw.js','ward-release.json'})
(P/'fonts-review-proof.json').write_text(json.dumps({'base':old,'revision':rev,'new_assets':new,'graph':suffix,'font_manifest':manifest,'files':allfiles},indent=2))
print('PASS exact base and all historical assets preserved, same seven static fonts, new graph',suffix,'and',len(new),'assets')
