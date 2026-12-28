"""Combine previously verified program views, member/hymn transformations, exact full-bleed art/footer, and new device-local appearance. Review-only; no deployment."""
import hashlib,json,pathlib,re,shutil,zipfile
Q=pathlib.Path('qa/ward-combined-theme');R=pathlib.Path('ward-central-bikol-review');P=R/'public';A=P/'assets'
def digest(b):return hashlib.sha1(b).hexdigest()
def read(p):return p.read_text()
def replace_exact(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a))
 return s.replace(a,b,1)
main=A/'index-program-views-f4436d001116.js'
assert digest(main.read_bytes())=='88f1ba564dd7b2973469d13d94b2468751e9b241'
old=read(main)
# Confirm the independent compact helper operates on the unchanged equivalent function span in the pinned original.
live=A/'index-bikol-nav-2f6b5ad5eab7.js';assert digest(live.read_bytes())=='9f44e35ff20fad4d4bff6eb95cad0afc39e66873'
base=read(live);i=old.index('function ga(');j=old.index('function va(',i);bi=base.index('function ga(');bj=base.index('function va(',bi)
assert old[i:j]==base[bi:bj], 'member/hymn span changed unexpectedly'
s=old[:i]+read(Q/'shared-functions.js')+old[j:]
s=replace_exact(s,'n.jsx(ga,{i:e,l:A,save:P,t:F},A)','n.jsx(ga,{i:e,l:A,programLanguage:Number.isInteger(I.programLanguage)?I.programLanguage:outputLocale("read"),save:P,t:F,manual:A===3?null:[st(e.num,A,`Hymn number|Bilang ng himno|Numero sa himno`,void 0,()=>e.stale=e.script.map(Boolean)),Ct(e)]},A)')
s=replace_exact(s,'C(e.k)&&A!==3&&st(e.num,A,`Hymn number|Bilang ng himno|Numero sa himno`,void 0,()=>e.stale=e.script.map(Boolean)),((C(e.k)&&A!==3)||[1,4,7,8,13,15,16].includes(e.k))&&Ct(e),','[1,4,7,8,13,15,16].includes(e.k)&&!C(e.k)&&Ct(e),')
s=replace_exact(s,'const wpL=k=>wpText[k][t.ui]||wpText[k][0];','const wpL=k=>wpText[k][t.ui]||wpText[k][0];\n'+read(Q/'appearance-component.js'))
s=replace_exact(s,'B===3&&n.jsxs(`div`,{className:`panel settings`,children:[st(t,','B===3&&n.jsxs(`div`,{className:`panel settings`,children:[wpAppearanceControl(),st(t,')
s=replace_exact(s,'[pe,me]=e.useState(!1)','[pe,me]=e.useState(()=>window.wardAppearance?.resolved()==="dark")')
s=replace_exact(s,'onClick:()=>me(!pe),children:n.jsx(_r,{})','"aria-label":F(`Toggle Conduct reading appearance|Palitan ang hitsura ng Conduct|Usba ang panagway sa Conduct`),"aria-pressed":pe,onClick:()=>me(!pe),children:n.jsx(_r,{})')
token=hashlib.sha256(s.encode()).hexdigest()[:12]
group=['index','index-es','jspdf','html2canvas','purify'];mapping={f'{x}-program-views-f4436d001116.js':f'{x}-combined-{token}.js' for x in group}
for fname,target in mapping.items():
 data=s if fname==main.name else read(A/fname)
 for a,b in mapping.items():data=data.replace(a,b)
 assert not any(a in data for a in mapping)
 (A/target).write_text(data)
changed=['public/'+x for x in ('index.html','sw.js','ward-release.json')]
changed += ['public/assets/'+x for x in mapping.values()]
def hashed_asset(src,prefix,ext):
 data=src.read_bytes();name=f'{prefix}-{hashlib.sha256(data).hexdigest()[:12]}.{ext}';(A/name).write_bytes(data);changed.append('public/assets/'+name);return '/assets/'+name
compact=hashed_asset(Q/'compact.css','ward-combined-directory','css')
hero=hashed_asset(Q/'hero.css','ward-combined-hero-footer','css')
# Retain exact approved light asset name and bytes.
lightsrc=Q/'valley-ridge.webp';assert digest(lightsrc.read_bytes())=='e279457684f84d9064e379e3be95db2b5ac4fc4c'
light='/assets/valley-complete-91c09e6b2ea1.webp';shutil.copyfile(lightsrc,P/light.lstrip('/'));changed.append('public'+light)
trace=hashed_asset(Q/'chapel-landscape-trace-dark.svg','ward-hero-dark-trace','svg')
runtime=hashed_asset(Q/'appearance-runtime.js','ward-appearance','js')
theme_css=read(Q/'appearance.css').replace('TRACE_ASSET',trace);name='ward-appearance-'+hashlib.sha256(theme_css.encode()).hexdigest()[:12]+'.css';(A/name).write_text(theme_css);theme='/assets/'+name;changed.append('public'+theme)
html=read(P/'index.html');assert html.count('ward-refresh-20261228-3')==1
html=replace_exact(html,f'<script type="module" crossorigin src="/assets/{main.name}"></script>',f'<script src="{runtime}"></script>\n<script type="module" crossorigin src="/assets/{mapping[main.name]}"></script>')
html=replace_exact(html,'</style><div id="root"></div>',f'</style>\n<link rel="stylesheet" href="{compact}">\n<link rel="stylesheet" href="{hero}">\n<link rel="stylesheet" href="{theme}">\n<div id="root"></div>')
(P/'index.html').write_text(html)
sw=read(P/'sw.js')
for a,b in mapping.items():sw=sw.replace(a,b)
m=re.search(r'const assets=(\[.*?\])\n',sw);assert m
assets=json.loads(m.group(1));assets=list(dict.fromkeys([*assets,compact,hero,light,trace,runtime,theme]))
sw=sw[:m.start(1)]+json.dumps(assets,separators=(',',':'))+sw[m.end(1):]
(P/'sw.js').write_text(sw)
assert json.loads(read(P/'ward-release.json'))['revision']=='ward-refresh-20261228-3'
assert all((P/x.lstrip('/')).exists() for x in [compact,hero,light,trace,runtime,theme])
assert 'apk-download-counter-f2bc141dceed.js' in html
# The previous intermediate JS graph was never published. Include only combined graph and referenced earlier CSS.
prog_css='public/assets/ward-program-views-87ff6aacbcf2.css';assert (R/prog_css).exists();changed.append(prog_css)
rows=[dict(file=f,sha=digest((R/f).read_bytes()),size=(R/f).stat().st_size) for f in dict.fromkeys(changed)]
with zipfile.ZipFile('ward-combined-theme-review.zip','w',zipfile.ZIP_DEFLATED) as z:
 for row in rows:z.write(R/row['file'],row['file'])
(R/'combined-theme-manifest.json').write_text(json.dumps({'baseDeployment':'dpl_AKDPUrYeFLcr5xa7QpXzApzotwT9','revision':'ward-refresh-20261228-3','main':mapping[main.name],'files':rows},indent=2))
print(json.dumps(rows,indent=2))
