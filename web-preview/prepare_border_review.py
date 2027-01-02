"""Create a review-only copy of the current web app. Never deploys or alters the live site."""
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
import json,re,hashlib
HERE=Path(__file__).resolve().parent
OUT=HERE/'public'
BASE='https://ward-program-planner.vercel.app'
sha=lambda b:hashlib.sha256(b).hexdigest()
def fetch(path):
 if not path.startswith('/') or path.startswith('//') or '..' in path:raise ValueError(path)
 with urlopen(Request(BASE+path,headers={'User-Agent':'Ward-Print-Review/1'}),timeout=45) as r:return r.read()
def once(s,old,new):
 if s.count(old)!=1:raise RuntimeError('Patch anchor changed: '+old[:100])
 return s.replace(old,new,1)
def main():
 index=fetch('/');sw=fetch('/sw.js')
 if sha(index)!='5dc1cc3b88da9d39be6a2a7e3d649cff0b626ff264a61affa6a5f087d6c486a5':
  raise RuntimeError('Live HTML changed; recheck and re-pin before building')
 paths=json.loads(re.search(rb'const assets=(\[.*?\])',sw).group(1))
 OUT.mkdir(exist_ok=True)
 def save(path):
  if path in ('/','/index.html'):return
  data=fetch(path);p=OUT/path.lstrip('/');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(save,paths))
 name='assets/index-print-border-cc1c436d7e64.js';p=OUT/name
 raw=p.read_bytes()
 if sha(raw)!='fc1ec5d4478118a5e352b580bc22661806929210f31953259b6e99eff45acaf9':raise RuntimeError('Live JS changed; recheck and re-pin')
 s=raw.decode()
 # The current print action calls window.print directly, which can be a no-op in mobile webviews.
 marker='function on(){'
 factory='''function wardPreviewPrint(){
 const n=I,t=be,e=se===0,r=e=>a(e,t),i=D(n,t),o=[n.ward,n.stake,gt(n,t),n.time,n.place,attendanceOutput(n,t),t===3?bikolDraft.strings.draftReviewNotice:""].filter(Boolean).join(" · "),s=n.items.filter(n=>!n.hidden&&(e||n.public)&&(![1,4,8,15,16].includes(n.k)||O(n,t)||e&&n.script[t]));
 const doc={paperStyle:Paper.styleOf(n),paperInfo:{ward:n.ward||"",stake:n.stake||"",details:[gt(n,t),n.time,n.place,attendanceOutput(n,t),t===3?bikolDraft.strings.draftReviewNotice:""].filter(Boolean).join(" · ")},title:i,meta:o,script:e,l:t,printFormat:j,printHalf:ge,rows:e?vl(n,s,t,i,c.map(r)).map(e=>[e.label,[e.cue,e.text].filter(Boolean).join("\\n")]):[...l.flatMap((e,t)=>n.roles[t]?[[r(e),n.roles[t]]]:[]),...s.map(e=>[r(c[e.k]),O(e,t)])]};
 window.wardPrintChoice(()=>wardPaperPdf(doc),()=>window.print(),wardPrintLabels(F));
 }
 '''
 s=once(s,marker,factory+marker)
 s=once(s,'onClick:()=>window.print(),children:[n.jsx(ai,{}),F("Print / PDF','onClick:()=>wardPreviewPrint(),children:[n.jsx(ai,{}),F("Print / PDF')
 s=once(s,'onClick:()=>window.print(),children:[K.jsx(ai,{}),','onClick:()=>window.wardPrintChoice(()=>wardPaperPdf(e),()=>window.print(),wardPrintLabels(t=>t.split("|")[e.l]||t.split("|")[0])),children:[K.jsx(ai,{}),')
 # Generate a real downloadable PDF using the app's existing fonts and drawing engine.
 s=once(s,'new jsPDF({unit:"pt",format:"a4",compress:true})','new jsPDF({unit:"pt",format:doc.printHalf?(doc.printFormat==="Letter"?[306,396]:"a5"):(doc.printFormat==="Letter"?"letter":"a4"),compress:true})')
 s=once(s,'const W=pdf.internal.pageSize.getWidth(),H=pdf.internal.pageSize.getHeight(),margin=54,bottom=H-52,bodyWidth=W-margin*2,gap=20;','const W=pdf.internal.pageSize.getWidth(),H=pdf.internal.pageSize.getHeight(),margin=doc.printHalf?36:54,bottom=H-(doc.printHalf?36:52),bodyWidth=W-margin*2,gap=20;')
 # Avoid two text columns on a small logical half-sheet page.
 s=once(s,'const two=Paper.useTwoColumns(style,doc.rows.map(row=>row.join(" ")),{script:doc.script})','const two=!doc.printHalf&&Paper.useTwoColumns(style,doc.rows.map(row=>row.join(" ")),{script:doc.script})')
 s=once(s,'style.header===4&&info.ward.length<95','style.header===4&&!doc.printHalf&&info.ward.length<95')
 s=once(s,'style.header===5){','style.header===5&&!doc.printHalf){')
 # Legacy frame is now always enclosed, including minimal and ribbon.
 p.write_text(s)
 html=index.decode().replace('ward-v0222-print-download-icons-20270102','ward-border-print-review-20270102').replace('</html>','<link rel="stylesheet" href="/assets/ward-print-choice.css"><script defer src="/assets/ward-print-choice.js"></script>\n</html>')
 (OUT/'index.html').write_text(html)
 for f in ('ward-print-choice.js','ward-print-choice.css'):
  (OUT/'assets'/f).write_bytes((HERE/f).read_bytes())
 swtext=sw.decode().replace('ward-v0222-print-download-icons-20270102','ward-border-print-review-20270102')
 swtext=swtext.replace('const assets=[','const assets=["/assets/ward-print-choice.js","/assets/ward-print-choice.css",',1)
 (OUT/'sw.js').write_text(swtext)
 print('Prepared isolated border/print review; no deployment')
if __name__=='__main__':main()
