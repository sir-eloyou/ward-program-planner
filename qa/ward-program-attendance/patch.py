"""Review-only delta from exact public v0.2.10 website overlay. No production changes."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,re
P=Path("ward-central-bikol-review/public");A=P/"assets";OUT=Path("ward-program-card-review");OUT.mkdir(exist_ok=True)
R=P.parent
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def sha(b):return hashlib.sha256(b).hexdigest()
def source(name):return (A/name).read_text()
old="a45e142ae112";chunks=["index","index-es","jspdf","html2canvas","purify"]
main_name="index-combined-"+old+".js";s=source(main_name)
# Strip only the UI aggregate; not the attendance field/storage/print/export.
start=s.index('ht.length>0&&(()=>{const recorded=ht.filter(program=>attendanceValue(program)!==null)')
end=s.index('wpView==="calendar"?wpCalendar()',start)
assert 'className:"panel attendance-overview attendance-highlight"' in s[start:end]
s=s[:start]+s[end:]
s=one(s,'n.jsxs("small",{className:"attendance-status wp-attendance",children:[n.jsx(aa,{"aria-hidden":true}),attendance===null?wpL("notRecorded"):F("Attendance|Dumalo|Mitambong")+": "+attendance]})',
'n.jsxs("div",{className:"attendance-status wp-attendance wp-attendance-strip","aria-label":F("Attendance|Dumalo|Mitambong")+": "+(attendance===null?wpL("notRecorded"):attendance),children:[n.jsx(aa,{"aria-hidden":true}),n.jsx("span",{className:"wp-attendance-label",children:F("Attendance|Dumalo|Mitambong")+(attendance===null?" · "+wpL("notRecorded"):"")}),n.jsx("strong",{className:"wp-attendance-number",children:attendance===null?"—":attendance})]})')

# Expose the existing paper design selector directly in the edit-side program view.
# One renderer and one saved paperStyle; editor and full preview are mutually exclusive.
old_button='R&&n.jsx("button",{className:"preview-design","aria-expanded":previewDesign,"aria-controls":"preview-design-options",onClick:()=>setPreviewDesign(!previewDesign),children:F("Design|Disenyo|Disenyo")})'
assert s.count(old_button)==1
start=s.index('R&&previewDesign&&n.jsxs("div",{id:"preview-design-options"')
end=s.index(',\n  vt.some(wt)',start)
old_options=s[start:end]
assert old_options.startswith('R&&previewDesign&&') and 'Paper.styleOf(I)[key]' in old_options and 'I.paperStyle={...I.paperStyle' in old_options
options=old_options.removeprefix('R&&previewDesign&&')
button=old_button.removeprefix('R&&').replace('children:F("Design|Disenyo|Disenyo")','children:[n.jsxs("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:1.8,"aria-hidden":true,children:[n.jsx("rect",{x:3,y:2,width:18,height:20,rx:2}),n.jsx("rect",{x:6,y:5,width:12,height:14,rx:1}),n.jsx("path",{d:"M9 12h6M12 9v6"})]}),F("Design|Disenyo|Disenyo")]')
# Reuse the existing paper choices exactly (7 border choices and 7 symbol choices).
s=one(s,old_button,'paperDesignButton()')
s=one(s,old_options,'paperDesignOptions()')
s=one(s,'function on(){return n.jsxs(', 'function paperDesignButton(){return '+button+'}function paperDesignOptions(){return previewDesign&&'+options+'}function on(){return n.jsxs(')
old_header='en=n.jsxs(`div`,{className:`bar controls`,children:[n.jsx(`div`,{className:`tabs`,children:tt.slice(0,L?2:3).map((e,t)=>n.jsx(`button`,{className:se===t?`on`:``,onClick:()=>ce(t),children:F(e)},t))}),ct(R?`print`:`read`,``)]})'
new_header='en=n.jsxs(n.Fragment,{children:[n.jsxs(`div`,{className:`bar controls`+(_t?" program-view-toolbar":""),children:[n.jsx(`div`,{className:`tabs`,children:tt.slice(0,L?2:3).map((e,t)=>n.jsx(`button`,{className:se===t?`on`:``,"aria-pressed":se===t,onClick:()=>ce(t),children:F(e)},t))}),_t?n.jsxs("div",{className:"program-view-controls-right",children:[paperDesignButton(),ct(R?`print`:`read`,``,true)]}):ct(R?`print`:`read`,``)]}),_t&&paperDesignOptions()]})'
s=one(s,old_header,new_header)
s=one(s,'function nt(e){_(!1),ee(e),oe(``),window.scrollTo(0,0)}','function nt(e){_(!1),ee(e),oe(``),setPreviewDesign(!1),window.scrollTo(0,0)}')

new=sha(s.encode())[:12]
assert new!=old
newfiles=[]
for c in chunks:
 oldname=c+"-combined-"+old+".js";newname=oldname.replace(old,new)
 data=(s if c=="index" else source(oldname)).replace(old,new)
 (A/newname).write_text(data);newfiles.append(A/newname)
oldcss="ward-program-views-87ff6aacbcf2.css"
css=source(oldcss)+"""
/* Existing program design selector now sits beside language in the live editor paper view. */
#root .program-view-toolbar{display:flex;align-items:center;flex-wrap:wrap;gap:8px;justify-content:space-between;min-width:0}
#root .program-view-toolbar .tabs{min-width:0;flex-wrap:wrap}
#root .program-view-controls-right{display:flex;align-items:center;gap:8px;min-width:0;flex-wrap:wrap;justify-content:flex-end}
#root .program-view-controls-right .preview-design{display:flex;align-items:center;justify-content:center;gap:6px;min-height:44px;border:1px solid #c5d2da;background:#fff;border-radius:8px;color:#173651;padding:8px 10px}
#root .program-view-controls-right .preview-design[aria-expanded=true]{background:#e3edf3;border-color:#195176}
#root .program-view-controls-right .preview-design svg{width:18px;height:18px;flex:none}
#root .program-view-toolbar .select{max-width:100%;min-width:0;margin:0}
#root .program-view-toolbar select{min-width:0;max-width:100%;min-height:44px}
#root .columns aside{min-width:0}
#root .columns aside .preview-design-options{box-sizing:border-box;min-width:0;width:100%;max-width:100%;margin:8px 0 12px;padding:8px;border-radius:10px;border:1px solid #c5d2da;background:#f5f8fa}
#root .columns aside .preview-design-options fieldset{min-width:0;border:0;margin:0 0 7px;padding:0}
#root .columns aside .paper-choices{display:grid;grid-template-columns:repeat(auto-fit,minmax(65px,1fr));gap:5px;min-width:0}
#root .columns aside .paper-choices button{min-width:0;min-height:64px;border:1px solid #c5d2da;white-space:normal;overflow-wrap:anywhere;padding:4px}
#root .columns aside .paper-choices button[aria-pressed=true]{border:2px solid #195176;background:#e3edf3}
html[data-ward-theme=dark] #root .program-view-controls-right .preview-design,html[data-ward-theme=dark] #root .columns aside .paper-choices button{background:#203247;color:#eff4fb;border-color:#718ba4}
html[data-ward-theme=dark] #root .program-view-controls-right .preview-design[aria-expanded=true],html[data-ward-theme=dark] #root .columns aside .paper-choices button[aria-pressed=true]{background:#39536d;border-color:#9bc9ef}
html[data-ward-theme=dark] #root .columns aside .preview-design-options{background:#293e55;color:#eff4fb;border-color:#41576f}
@media(max-width:767px){#root .columns aside{display:block;width:100%;max-width:100%;position:static}#root .program-view-controls-right{justify-content:flex-start}}
@media print{#root .program-view-toolbar,#root .columns aside .preview-design-options{display:none!important}}
/* Program-card attendance Design C: a compact full-width data strip. */
#root .wp-entry .wp-attendance-strip{display:flex;align-items:center;gap:7px;min-width:0;width:100%;padding:5px 8px;background:#e3edf3;border-radius:8px;color:#173651;opacity:1;font-size:.78rem;line-height:1.2;box-sizing:border-box}
#root .wp-entry .wp-attendance-strip svg{display:block!important;visibility:visible!important;width:18px;height:18px;flex:0 0 18px;color:#195176;stroke:currentColor}
#root .wp-entry .wp-attendance-label{flex:1;min-width:0;overflow-wrap:anywhere}
#root .wp-entry .wp-attendance-number{display:block;background:none!important;border:0!important;border-radius:0!important;padding:0!important;margin:0!important;box-shadow:none!important;font-size:1.4rem;line-height:1.2;flex-shrink:1;min-width:0;text-align:right;font-variant-numeric:tabular-nums;font-weight:700;color:#173651;overflow-wrap:anywhere}
html[data-ward-theme=dark] #root .wp-entry .wp-attendance-strip{background:#30475d;color:#bac9d9}
html[data-ward-theme=dark] #root .wp-entry .wp-attendance-strip svg{color:#e7c575}
html[data-ward-theme=dark] #root .wp-entry .wp-attendance-number{color:#eff4fb}
@media(max-width:480px){#root .wp-programs.wp-list .wp-entry{padding:7px;gap:8px}#root .wp-programs.wp-list .wp-entry .wp-desc{gap:3px}}\n@media(max-width:360px){#root .wp-entry .wp-attendance-strip{gap:4px;padding:4px 5px}#root .wp-entry .wp-attendance-strip svg{width:15px;height:15px;flex-basis:15px}#root .wp-entry .wp-attendance-number{font-size:1.25rem}}
"""
newcss="ward-program-views-"+sha(css.encode())[:12]+".css";(A/newcss).write_text(css);newfiles.append(A/newcss)
revision="ward-refresh-20261228-5"
for f in [P/"index.html",P/"sw.js"]:
 oldtext=f.read_text()
 assert old in oldtext and oldcss in oldtext and "ward-refresh-20261228-4" in oldtext
 f.write_text(oldtext.replace(old,new).replace(oldcss,newcss).replace("ward-refresh-20261228-4",revision));newfiles.append(f)
(P/"ward-release.json").write_text(json.dumps({"revision":revision})+"\n");newfiles.append(P/"ward-release.json")
with ZipFile(OUT/"Ward-program-attendance-design-C-review-overlay.zip","w",ZIP_DEFLATED) as z:
 for f in newfiles:z.write(f,f.relative_to(R).as_posix())
(OUT/"proof.json").write_text(json.dumps({"revision":revision,"scope":"attendance summary removed; individual cards Design C; no production publish","files":[{"path":str(f.relative_to(R)),"sha1":hashlib.sha1(f.read_bytes()).hexdigest(),"size":f.stat().st_size} for f in newfiles]},indent=2)+"\n")
print("PASS exact v0.2.10 web source patch; preserved signed APK link, storage, export and old asset files")
