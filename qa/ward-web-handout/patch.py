from pathlib import Path
import hashlib,json,shutil,sys,re
base,out,proof=map(Path,sys.argv[1:])
root=Path(__file__).resolve().parent
proof.mkdir(parents=True,exist_ok=True)
oldrev="ward-refresh-20261230-apk-214-11"
newrev="ward-refresh-20261230-handout-12"
app="index-home-templates-3cfabc13eb34.js"
assert json.loads((base/"ward-release.json").read_text())=={"revision":oldrev}
assert hashlib.sha256((base/"assets"/app).read_bytes()).hexdigest()=="3cfabc13eb3403f37e28c76f76ce012262ef404c88a64866ea6c16fd76b3328a"
assert "apk-download-counter-bb81d6fa0415.js" in (base/" index.html".strip()).read_text()
shutil.copytree(base,out)
def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
s=(base/"assets"/app).read_text()
mapping=json.loads((root/"hymn-links.json").read_text())
assert mapping["schemaVersion"]==1 and mapping["bookCodes"]=={"h":"manual/hymns","n":"music/hymns-for-home-and-church"}
assert {lang:len(rows) for lang,rows in mapping["links"].items()}=={"eng":431,"tgl":272,"ceb":237}
for lang,rows in mapping["links"].items():
    for num,(book,slug) in rows.items():
        assert re.fullmatch(r"\d{1,4}",num) and book in mapping["bookCodes"] and re.fullmatch(r"[a-z0-9-]+",slug)
helper=(root/"handout.js").read_text().replace("__WARD_HYMN_MAP__",json.dumps(mapping,ensure_ascii=False,separators=(",",":")))
s=once(s,"function cl({doc:e}){",helper+"\nfunction cl({doc:e}){")
s=once(s,'className:`sharedPaper`,lang:[`en`,`tl`,`ceb`,`bik`][e.l],children:', 'className:`sharedPaper`,lang:[`en`,`tl`,`ceb`,`bik`][e.l],...(!e.script?wardHandoutProps():{}),children:')
s=once(s,'e.rows.map(([e,t],n)=>K.jsxs(`section`,{children:[K.jsx(`b`,{children:e}),K.jsx(`div`,{children:t})]},n))','e.rows.map(([label,value],n)=>K.jsxs(`section`,{children:[K.jsx(`b`,{children:label}),K.jsx(`div`,{children:wardSharedHymn(K,label,value,e.l,e.script)})]},n))')
s=once(s,'[`Print`,`I-print`,`I-print`,`I-print`][e.l]]})]}),K.jsx(cl,{doc:e})', '[`Print`,`I-print`,`I-print`,`I-print`][e.l]]}),!e.script&&wardFullscreenButton(K,e.l,()=>document.querySelector("#root article.sharedPaper[data-ward-handout]"))]}),K.jsx(cl,{doc:e})')
# Local handout exclusively: not Agenda, Script or conduct view.
s=once(s,'className:ge&&(!ye||R)?`half`:``,children:', 'className:ge&&(!ye||R)?`half`:``,...(R?wardHandoutProps():{}),children:')
s=once(s,'n.jsx(`div`,{children:O(e,be)}),!R&&n.jsx(`em`,{children:e.notes})','n.jsx(`div`,{children:R?wardLocalHymn(n,e,be,O(e,be)):O(e,be)}),!R&&n.jsx(`em`,{children:e.notes})')
s=once(s,'children:[paperDesignButton(),ct(R?`print`:`read`,``,true)]','children:[paperDesignButton(),ct(R?`print`:`read`,``,true),R&&wardFullscreenButton(n,be,()=>document.querySelector("#root .columns aside article[data-ward-handout]"))]')
s=once(s,'  paperDesignOptions(),\n  vt.some(wt)&&n.jsx("strong",{className:"preview-translation-alert"', '  R&&wardFullscreenButton(n,be,()=>document.querySelector("#root .preview-layout article[data-ward-handout]")),\n  paperDesignOptions(),\n  vt.some(wt)&&n.jsx("strong",{className:"preview-translation-alert"')
appnew="index-handout-"+hashlib.sha256(s.encode()).hexdigest()[:12]+".js"
(out/"assets"/appnew).write_text(s)
css=(root/"style.css").read_bytes();cssnew="ward-handout-"+hashlib.sha256(css).hexdigest()[:12]+".css"
(out/"assets"/cssnew).write_bytes(css)
idx=(base/"index.html").read_text()
idx=once(once(idx,oldrev,newrev),app,appnew)
idx=once(idx,'<link rel="stylesheet" href="/assets/ward-program-views-62a2738c24f8.css">','<link rel="stylesheet" href="/assets/ward-program-views-62a2738c24f8.css">\n<link rel="stylesheet" href="/assets/'+cssnew+'">')
(out/"index.html").write_text(idx)
sw=(base/"sw.js").read_text()
sw=once(once(sw,oldrev,newrev),'"/assets/'+app+'"','"/assets/'+appnew+'","/assets/'+cssnew+'"')
(out/"sw.js").write_text(sw)
(out/"ward-release.json").write_text(json.dumps({"revision":newrev})+"\n")
changed=["index.html","sw.js","ward-release.json","assets/"+appnew,"assets/"+cssnew]
for f in base.rglob("*"):
    if f.is_file() and str(f.relative_to(base)) not in changed:assert (out/f.relative_to(base)).read_bytes()==f.read_bytes(),f
p={"base":oldrev,"revision":newrev,"app":appnew,"style":cssnew,"changed":{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in changed},"sourceMapCounts":{lang:len(rows) for lang,rows in mapping["links"].items()},"apkCounterUnchanged":True}
(proof/"handout-proof.json").write_text(json.dumps(p,indent=2)+"\n")
print(json.dumps(p,indent=2))
