from pathlib import Path
import sys,hashlib,json,shutil,re
ROOT=Path(__file__).resolve().parent
def once(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b,1)
def patch(s,design):
 # Reuse the exact immutable/native style model in the browser bundle.
 design=design.replace("module.exports=","return ")
 p=s.index("const Paper=(()=>{");q=s.index("})();",p)+5
 s=s[:p]+"const Paper=(()=>{"+design+"})();"+s[q:]
 s=once(s,"function v({program={}})","function v({program={},part='all'})")
 s=once(s,'children:[b.jsx(`div`,{"aria-hidden":`true`,className:`folio frame-`+frame','children:[part!=="mark"&&b.jsx(`div`,{"aria-hidden":`true`,className:`folio frame-`+frame')
 s=once(s,'}),mark===6?null:mark?b.jsx(`img`','}),part==="frame"||mark===6?null:mark?b.jsx(`img`')
 s=once(s,'function cl({doc:e}){',(ROOT/'paper-helper.js').read_text()+"\nfunction cl({doc:e}){")
 # Structured share fields are bounded and validated in rendering helper; public
 # rows retain exact hymn links and old link wire format.
 s=once(s,'className:`sharedPaper`,lang:[`en`,`tl`,`ceb`,`bik`][e.l],...(!e.script?wardHandoutProps():{}),children:[K.jsx(v,{program:e}),K.jsxs(`center`,{children:[K.jsx(`h2`,{children:e.title}),e.meta]}),e.rows.map(([label,value],n)=>K.jsxs(`section`,{children:[K.jsx(`b`,{children:label}),K.jsx(`div`,{children:wardSharedHymn(K,label,value,e.l,e.script)})]},n))]',
 '''className:`sharedPaper`+wardPaperClass(e),lang:[`en`,`tl`,`ceb`,`bik`][e.l],...(!e.script?wardHandoutProps():{}),children:[wardPaperHead(K,e,wardShareInfo(e),[K.jsx(v,{program:e}),K.jsxs(`center`,{children:[K.jsx(`h2`,{children:e.title}),e.meta]})]),wardPaperBody(K,e,e.rows.map(([label,value],n)=>K.jsxs(`section`,{children:[K.jsx(`b`,{children:label}),K.jsx(`div`,{children:wardSharedHymn(K,label,value,e.l,e.script)})]},n)),e.rows.map(row=>row.join(" ")),{script:e.script})]''')
 # Preserve legacy downloads, new style uses a paginated layout.
 s=once(s,'async function ul(e){let[{jsPDF:t},n]=await Promise.all','async function ul(e){if(wardPaperModern(e))return wardPaperPdf(e);let[{jsPDF:t},n]=await Promise.all')
 s=once(s,'archived:!1,combineTalks:!0}}var S=new nu','archived:!1,combineTalks:!0,paperStyle:Paper.newPaperStyle()}}var S=new nu')
 # Picker state lives inside the existing planner component (not hook in a conditional).
 s=once(s,'function paperDesignOptions(){return previewDesign&&n.jsxs(', 'function paperDesignOptionsOld(){return previewDesign&&n.jsxs(')
 a=s.index('function paperDesignOptionsOld()');b=s.index('function on(){',a)
 s=s[:a]+'''function paperDesignOptions(){return previewDesign&&n.jsx(WardPaperPicker,{jsx:n,React:e,program:I,t:F,onChange:(key,value)=>{I.paperStyle={...Paper.styleOf(I),[key]:value};P()},title:D(I,be),info:{ward:I.ward,stake:I.stake,details:[gt(I,be),I.time,I.place].filter(Boolean).join(" · ")}})}'''+s[b:]
 # Preserve exact sibling hymn renderers and reader functions, only wrap their
 # original sections as an ordered column body; title/header fields extracted
 # from public fields already rendered by the original preview.
 old='function on(){return n.jsxs(`article`,{lang:i[be],className:ge&&(!ye||R)?`half`:``,...(R?wardHandoutProps():{}),children:[n.jsx(v,{program:I}),n.jsxs(`center`,{children:[n.jsxs(`small`,{children:[I.ward,` `,I.stake]}),n.jsx(`h2`,{children:D(I,be)}),gt(I,be),` · `,I.time,` `,I.place,be===3&&n.jsx("small",{children:bikolDraft.strings.draftReviewNotice}),attendanceOutput(I,be)&&n.jsx(`div`,{className:`attendance-output`,children:attendanceOutput(I,be)})]}),se!==0&&l.map((e,t)=>I.roles[t]&&n.jsxs(`p`,{children:[Se(e),` — `,I.roles[t]]},e)),se?vt.map(e=>n.jsxs(`section`,{children:[n.jsx(`b`,{children:Se(c[e.k])}),n.jsx(`div`,{children:R?wardLocalHymn(n,e,be,O(e,be)):O(e,be)}),!R&&n.jsx(`em`,{children:e.notes})]},e.id)):bt.map(e=>n.jsxs(`section`,{children:[n.jsx(`b`,{children:e.label}),e.cue&&n.jsx(`em`,{className:`cue`,children:e.cue}),n.jsx(`div`,{children:e.text}),n.jsx(`em`,{children:e.notes})]},e.id))]})}'
 new='''function on(){
 const rows=se?vt.map(e=>n.jsxs(`section`,{children:[n.jsx(`b`,{children:Se(c[e.k])}),n.jsx(`div`,{children:R?wardLocalHymn(n,e,be,O(e,be)):O(e,be)}),!R&&n.jsx(`em`,{children:e.notes})]},e.id)):bt.map(e=>n.jsxs(`section`,{children:[n.jsx(`b`,{children:e.label}),e.cue&&n.jsx(`em`,{className:`cue`,children:e.cue}),n.jsx(`div`,{children:e.text}),n.jsx(`em`,{children:e.notes})]},e.id));
 const roles=se!==0?l.map((e,t)=>I.roles[t]&&n.jsxs(`p`,{children:[Se(e),` — `,I.roles[t]]},e)).filter(Boolean):[];
 const roleText=se!==0?l.map((e,t)=>I.roles[t]&&Se(e)+" — "+I.roles[t]).filter(Boolean):[];
 const values=roleText.concat(se?vt.map(e=>Se(c[e.k])+" "+O(e,be)+(e.notes||"")):bt.map(e=>[e.label,e.cue,e.text,e.notes].filter(Boolean).join(" ")));
 const info={ward:I.ward,stake:I.stake,title:D(I,be),details:[gt(I,be),I.time,I.place].filter(Boolean).join(" · "),attendance:attendanceOutput(I,be),notice:be===3?bikolDraft.strings.draftReviewNotice:""};
 const old=[n.jsx(v,{program:I}),n.jsxs(`center`,{children:[n.jsxs(`small`,{children:[I.ward,` `,I.stake]}),n.jsx(`h2`,{children:D(I,be)}),gt(I,be),` · `,I.time,` `,I.place,be===3&&n.jsx("small",{children:bikolDraft.strings.draftReviewNotice}),attendanceOutput(I,be)&&n.jsx(`div`,{className:`attendance-output`,children:attendanceOutput(I,be)})]})];
 return n.jsxs(`article`,{lang:i[be],className:(ge&&(!ye||R)?`half`:``)+wardPaperClass(I),...(R?wardHandoutProps():{}),children:[wardPaperHead(n,I,info,old),wardPaperBody(n,I,roles.concat(rows),values,{half:!!ge,script:se===0})]})}
 '''
 s=once(s,old,new)
 s=once(s,'return{paperStyle:Paper.styleOf(n),title:i,meta:o,script:e,l:t,rows:','return{paperStyle:Paper.styleOf(n),paperInfo:{ward:n.ward||"",stake:n.stake||"",details:[gt(n,t),n.time,n.place,attendanceOutput(n,t),t===3?bikolDraft.strings.draftReviewNotice:""].filter(Boolean).join(" · ")},title:i,meta:o,script:e,l:t,rows:')
 return s
def main():
 base,out,proof=map(Path,sys.argv[1:])
 oldrev='ward-refresh-20261230-handout-12';newrev='ward-refresh-20261230-paper-design-review-13';app='index-handout-37c9e828c3b6.js'
 assert json.loads((base/'ward-release.json').read_text())=={'revision':oldrev}
 assert hashlib.sha256((base/'assets'/app).read_bytes()).hexdigest()=='37c9e828c3b6c3b91dabb53fc16140193b5e3a5f42eeeeaefb15d2abcc7c41b1'
 shutil.copytree(base,out);proof.mkdir(parents=True,exist_ok=True)
 s=patch((base/'assets'/app).read_text(),(ROOT/'design.js').read_text())
 # This inherited combined jsPDF chunk graph referenced an obsolete main
 # module, causing a second root mount on Share PDF. Retarget its exact
 # dependency graph to this reviewed app; preserve all prior immutable assets.
 chunks=['jspdf','html2canvas','index-es','purify']
 oldchunks=[name+'-combined-f44e9187c0f0.js' for name in chunks]
 chunkbytes={name:(base/'assets'/name).read_bytes() for name in oldchunks}
 seed=hashlib.sha256(s.encode()+b''.join(chunkbytes.values())).hexdigest()[:12]
 appnew='index-paper-review-'+seed+'.js'
 rename={'index-combined-f44e9187c0f0.js':appnew,app:appnew}
 rename.update({old:name+'-paper-review-'+seed+'.js' for old,name in zip(oldchunks,chunks)})
 def retarget(value):
    for old,new in rename.items():value=value.replace(old,new)
    return value
 (out/'assets'/appnew).write_text(retarget(s))
 newchunks=[]
 for name,blob in chunkbytes.items():
    target=rename[name];(out/'assets'/target).write_text(retarget(blob.decode()));newchunks.append('assets/'+target)
 css=(ROOT/'paper-style.css').read_bytes();cssnew='ward-paper-review-'+hashlib.sha256(css).hexdigest()[:12]+'.css';(out/'assets'/cssnew).write_bytes(css)
 idx=(base/'index.html').read_text();idx=retarget(once(idx,oldrev,newrev))
 link=re.search(r'<link rel="stylesheet" href="/assets/ward-handout-[0-9a-f]+\\.css">',idx)
 assert link,"exact handout stylesheet missing"
 idx=once(idx,link.group(0),link.group(0)+'\\n<link rel="stylesheet" href="/assets/'+cssnew+'">')
 (out/'index.html').write_text(idx)
 sw=(base/'sw.js').read_text();sw=once(sw,oldrev,newrev)
 for old,new in rename.items():sw=sw.replace(old,new)
 # Precaching explicit graph assets is required for offline PDF.
 for asset in [cssnew,*[x.split('/')[-1] for x in newchunks]]:
    if '"/assets/'+asset+'"' not in sw:
       sw=once(sw,'"/assets/'+appnew+'"','"/assets/'+appnew+'","/assets/'+asset+'"')
 (out/'sw.js').write_text(sw);(out/'ward-release.json').write_text(json.dumps({'revision':newrev})+'\\n')
 changed=['index.html','sw.js','ward-release.json','assets/'+appnew,'assets/'+cssnew]+newchunks
 for f in base.rglob('*'):
    if f.is_file() and str(f.relative_to(base)) not in changed:assert (out/f.relative_to(base)).read_bytes()==f.read_bytes(),f
 (proof/'paper-proof.json').write_text(json.dumps({'base':oldrev,'revision':newrev,'app':appnew,'style':cssnew,'changed':{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in changed},'deployed':False},indent=2)+'\n')
if __name__=='__main__':main()
