import pathlib, shutil, hashlib, json, re, sys
base,out,proof=map(pathlib.Path,sys.argv[1:]);shutil.copytree(base,out);proof.mkdir(parents=True,exist_ok=True)
A='index-paper-review-fe4f59839bb2.js';old='ward-refresh-20261230-paper-banner-14';new='ward-refresh-20261230-mobile-preview-review-15'
assert json.loads((base/'ward-release.json').read_text())=={'revision':old}
assert hashlib.sha256((base/'assets'/A).read_bytes()).hexdigest()=='db96fc69cbfbc8b5f85dba6037eeb5f19ab867f8c84743f5ac02460667d852d8'
s=(base/'assets'/A).read_text()
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
s=once(s,'[wpTemplateFocus,wpSetTemplateFocus]=e.useState(!1);','[wpTemplateFocus,wpSetTemplateFocus]=e.useState(!1);const wardMobileEditMemo=e.useRef(null),wardMobileRoute=()=>window.matchMedia("(max-width:679px)").matches;')
# Preserve the exact existing edit route/preview renderer; only mobile transitions manage scroll and details.
s=once(s,'function it(e,n=`edit`){','''function wardMobilePreview(){if(!wardMobileRoute()){ce(2);nt("preview");return}const open=[...document.querySelectorAll(".ward-editor-columns details")].map(x=>x.open);wardMobileEditMemo.current={id:I.id,y:window.scrollY,open};ce(2);nt("preview");requestAnimationFrame(()=>requestAnimationFrame(()=>{document.querySelector(".preview-control-title")?.setAttribute("tabindex","-1");document.querySelector(".preview-control-title")?.focus({preventScroll:true});window.scrollTo(0,0)}))}
function wardMobileEdit(){let memo=wardMobileEditMemo.current;nt("edit");if(!wardMobileRoute())return;requestAnimationFrame(()=>requestAnimationFrame(()=>{if(memo?.id===I.id){[...document.querySelectorAll(".ward-editor-columns details")].forEach((x,i)=>{if(memo.open[i])x.open=true});window.scrollTo(0,memo.y)}document.querySelector(".ward-mobile-editor-tabs .ward-editor-edit")?.focus({preventScroll:true})}))}
function wardMobileTabs(){return n.jsxs("div",{className:"ward-mobile-editor-tabs",role:"navigation","aria-label":F("Program editor views|Mga view ng editor|Mga view sa editor"),children:[
n.jsxs("button",{type:"button",className:"ward-editor-edit"+(_t?" active":""),"aria-pressed":_t,onClick:()=>{if(!_t)wardMobileEdit()},children:[n.jsx(Cr,{}),F(Ee[0])]}),
n.jsxs("button",{type:"button",className:"ward-editor-preview"+(ye?" active":""),"aria-pressed":ye,onClick:()=>{if(!ye)wardMobilePreview()},children:[n.jsx(ai,{}),F("Preview|Tingnan|Tan-awa")]})]})}
function it(e,n=`edit`){wardMobileEditMemo.current=null;''')
s=once(s,'onClick:()=>nt(ye?`edit`:wpEditorReturn)','onClick:()=>ye?wardMobileEdit():nt(wpEditorReturn)')
s=once(s,'className:`outline`,onClick:()=>{ce(2),nt(`preview`)},children:[n.jsx(ai,{}),F(`Preview & print','className:`outline ward-desktop-preview`,onClick:()=>{ce(2),nt(`preview`)},children:[n.jsx(ai,{}),F(`Preview & print')
s=once(s,'_t&&n.jsxs(`div`,{className:`columns`','_t&&n.jsxs(`div`,{className:`columns ward-editor-columns`')
s=once(s,']}),L&&n.jsxs(`div`,{className:`live `',']}),(_t||ye)&&wardMobileTabs(),L&&n.jsxs(`div`,{className:`live `')
chunks=['jspdf','html2canvas','index-es','purify']; oldC=[x+'-paper-review-fe4f59839bb2.js' for x in chunks]; cb={x:(base/'assets'/x).read_bytes() for x in oldC};h=hashlib.sha256(s.encode()+b''.join(cb.values())).hexdigest()[:12];app='index-mobile-preview-'+h+'.js'
ren={A:app,**{k:n+'-mobile-preview-'+h+'.js' for k,n in zip(oldC,chunks)}}
def ret(v):
 for a,b in ren.items():v=v.replace(a,b)
 return v
(out/'assets'/app).write_text(ret(s));newchunks=[]
for a,b in cb.items():
 name=ren[a];(out/'assets'/name).write_text(ret(b.decode()));newchunks.append('assets/'+name)
css='''#root .ward-mobile-editor-tabs{display:none!important}
@media screen and (max-width:679px){
html:has(#root .ward-mobile-editor-tabs){scroll-padding-bottom:calc(86px + env(safe-area-inset-bottom,0px))}
#root .ward-editor-columns :is(summary,input,textarea,select,button),#root .preview-layout :is(button,select,a){scroll-margin-bottom:calc(86px + env(safe-area-inset-bottom,0px))}
#root .ward-editor-columns>aside{display:none!important}
#root .ward-desktop-preview{display:none!important}
#root main.wrap:has(>.ward-mobile-editor-tabs){padding-bottom:calc(104px + env(safe-area-inset-bottom,0px))!important}
#root .ward-mobile-editor-tabs{--mobile-tab-bg:#fff;--mobile-tab-line:#c6d6df;--mobile-tab-text:#526c7e;--mobile-tab-active:#1b5575;--mobile-tab-selected:#e3edf4;position:fixed;z-index:22;top:auto;bottom:0;left:0;right:0;height:auto;display:grid!important;grid-template-columns:1fr 1fr;gap:10px;padding:10px max(14px,env(safe-area-inset-right,0px)) calc(10px + env(safe-area-inset-bottom,0px)) max(14px,env(safe-area-inset-left,0px));background:var(--mobile-tab-bg);border-top:1px solid var(--mobile-tab-line);box-shadow:0 -4px 18px #13233317;box-sizing:border-box}
#root .ward-mobile-editor-tabs button{display:flex;align-items:center;justify-content:center;gap:8px;min-width:0;height:auto;min-height:48px;padding:8px 12px;border:1px solid transparent;border-radius:10px;color:var(--mobile-tab-text);background:transparent;font:700 15px/1.2 "Source Sans 3 Variable",sans-serif}
#root .ward-mobile-editor-tabs button svg{display:block;width:21px;height:21px;flex-shrink:0}
#root .ward-mobile-editor-tabs button.active{color:var(--mobile-tab-active);background:var(--mobile-tab-selected);border-color:var(--mobile-tab-line)}
#root .ward-mobile-editor-tabs button:focus-visible{outline:2px solid var(--mobile-tab-active);outline-offset:2px}
html[data-ward-theme=dark] #root .ward-mobile-editor-tabs{--mobile-tab-bg:#172c3e;--mobile-tab-line:#476174;--mobile-tab-text:#bccbd8;--mobile-tab-active:#d3e9fc;--mobile-tab-selected:#29475d}
#root .preview-control-title:focus{outline:none}
}
@media print{#root .ward-mobile-editor-tabs{display:none!important}}'''
n='ward-mobile-preview-'+hashlib.sha256(css.encode()).hexdigest()[:12]+'.css';(out/'assets'/n).write_text(css)
idx=ret(once((base/'index.html').read_text(),old,new));idx=once(idx,'</html>','<link rel="stylesheet" href="/assets/'+n+'">\n</html>');(out/'index.html').write_text(idx)
sw=ret(once((base/'sw.js').read_text(),old,new));sw=once(sw,'"/assets/'+app+'"','"/assets/'+app+'","/assets/'+n+'"');(out/'sw.js').write_text(sw)
(out/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
changed=['index.html','sw.js','ward-release.json','assets/'+app,'assets/'+n]+newchunks
for f in base.rglob('*'):
 if f.is_file() and str(f.relative_to(base)) not in changed:assert (out/f.relative_to(base)).read_bytes()==f.read_bytes(),f
(proof/'mobile-preview-proof.json').write_text(json.dumps({'base':old,'revision':new,'app':app,'style':n,'changed':{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in changed}},indent=2)+'\n')
