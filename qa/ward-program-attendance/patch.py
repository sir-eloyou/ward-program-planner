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
new=sha(s.encode())[:12]
assert new!=old
newfiles=[]
for c in chunks:
 oldname=c+"-combined-"+old+".js";newname=oldname.replace(old,new)
 data=(s if c=="index" else source(oldname)).replace(old,new)
 (A/newname).write_text(data);newfiles.append(A/newname)
oldcss="ward-program-views-87ff6aacbcf2.css"
css=source(oldcss)+"""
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
