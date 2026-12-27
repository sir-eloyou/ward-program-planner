import pathlib,hashlib
root=pathlib.Path('ward-web-hymn')
(root/'new/assets').mkdir(parents=True,exist_ok=True)
assert hashlib.sha256((root/'old/index.html').read_bytes()).hexdigest()=='fcd024ba570db14d8b21f848dd1a2c979ebb11499ac9fd52bbd01ad15c2f13d0'
s=(root/'old/assets/index.js').read_text()
assert hashlib.sha256((root/'old/assets/index.js').read_bytes()).hexdigest()=='3ffe56383d5efa0855ddd7e339d3cb306cb492bb30d7c1b38db4030d97391814'
replacements=[
('function ee(e,t){let n=t=>e.num[t]?.trim()||e.text[t]?.trim(),r=n(t)?t:D.findIndex((e,t)=>n(t));return{number:e.num[r]?.trim()||``,title:e.text[r]?.trim()||``,fallback:r>=0&&r!==t?D[r]:``}}','function ee(e,t){const explicit=Number.isInteger(e.hymnEdition)&&e.hymnEdition>=0&&e.hymnEdition<3,requested=explicit?e.hymnEdition:t;let n=t=>e.num[t]?.trim()||e.text[t]?.trim(),r=n(requested)?requested:D.findIndex((e,t)=>n(t));return{number:e.num[r]?.trim()||``,title:e.text[r]?.trim()||``,fallback:r>=0&&r!==requested?D[r]:``,edition:r>=0?D[r]:``,editionIndex:r,explicit,requested:D[requested]}}const resolveHymnEdition=ee;'),
('e.text=i.map(e=>e?.[1]||``),e.stale=e.script.map(Boolean)','e.text=i.map(e=>e?.[1]||``),e.hymnEdition=i[t]?t:i.findIndex(Boolean),e.stale=e.script.map(Boolean)'),
('d&&p(d),f.fallback&&W.jsxs(`strong`,{children:[D[t],','d&&p(d),W.jsx(`small`,{children:r(`Hymn edition for all outputs|Edisyon ng himno sa lahat ng output|Edisyon sa himno sa tanang output`)}),W.jsxs(`div`,{className:`tabs`,children:[W.jsx(`button`,{className:e.hymnEdition==null?`on`:``,onClick:()=>{delete e.hymnEdition;e.stale=e.script.map(Boolean);n()},children:r(`Match program language|Itugma sa wika ng programa|Ipares sa pinulongan sa programa`)}),...D.map((language,edition)=>W.jsx(`button`,{className:e.hymnEdition===edition?`on`:``,onClick:()=>{e.hymnEdition=edition;e.stale=e.script.map(Boolean);n()},children:r(`Use|Gamitin ang|Gamita ang`)+` `+language},`hymn-edition-`+edition))]}),W.jsx(`small`,{children:r(`Selected output edition|Napiling edisyon ng output|Napiling edisyon sa output`)+`: `+(f.edition||r(`Not set|Hindi pa napili|Wala pa mapili`))}),f.fallback&&W.jsxs(`strong`,{children:[f.requested,'),
('let{number:n,title:r,fallback:i}=ee(e,t);return[i,n&&`#`+n,r].filter(Boolean).join(` · `)','let{number:n,title:r,fallback:i,edition,editionIndex,explicit}=ee(e,t);return[i||(explicit&&editionIndex!==t?edition:``),n&&`#`+n,r].filter(Boolean).join(` · `)'),
('let wt=e=>e.stale[be]||[e.text,e.num].some(e=>!e[be]&&e.some(Boolean))','let wt=e=>e.stale[be]||(C(e.k)&&Number.isInteger(e.hymnEdition)&&e.hymnEdition>=0&&e.hymnEdition<3?!!resolveHymnEdition(e,be).fallback:[e.text,e.num].some(e=>!e[be]&&e.some(Boolean)))')
]
for old,new in replacements:
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new,1)
b=s.encode();sha=hashlib.sha256(b).hexdigest()
name='index-hymn-edition-'+sha[:12]+'.js'
(root/'new/assets'/name).write_bytes(b)
h=(root/'old/index.html').read_text()
assert h.count('/assets/index-rn-download-3ffe56383d5e.js')==1
(root/'new/index.html').write_text(h.replace('/assets/index-rn-download-3ffe56383d5e.js','/assets/'+name))
# Scope screen-only to the editor's actual program metadata grid. Keep print
# layout, program content, other forms, APK link and existing storage intact.
css = """<style id="ward-program-form-fit">@media screen{
#root .columns .panel.grid:has(>label.attendance-field){grid-template-columns:repeat(2,minmax(0,1fr));gap:11px 16px;align-items:start}
#root .columns .panel.grid:has(>label.attendance-field)>*,#root .columns .panel.grid:has(>label.attendance-field) label{min-width:0;max-width:100%;margin:0;line-height:1.35}
#root .columns .panel.grid:has(>label.attendance-field) input:not([type=checkbox]),#root .columns .panel.grid:has(>label.attendance-field) select{box-sizing:border-box;width:100%;min-width:0;max-width:100%;min-inline-size:0;margin:5px 0 0;min-height:44px}
#root .columns .panel.grid:has(>label.attendance-field) input[type=date],#root .columns .panel.grid:has(>label.attendance-field) input[type=time]{appearance:none;-webkit-appearance:none;display:block;padding:10px;overflow:hidden}
#root .columns .panel.grid:has(>label.attendance-field) input::-webkit-date-and-time-value{min-width:0;min-inline-size:0;margin:0;padding:0;text-align:center}
#root .columns .panel.grid:has(>label.attendance-field) .attendance-field small{display:block;margin:6px 0 0;font-size:13px;line-height:1.35;font-weight:400;overflow-wrap:anywhere}
#root .columns .panel.grid:has(>label.attendance-field)>label:has(>input[type=checkbox]){display:flex;gap:7px;align-items:flex-start;padding-top:24px}
#root .columns .panel.grid:has(>label.attendance-field)>label:has(>input[type=checkbox])>input{margin:2px 0 0;flex:0 0 auto}
}@media screen and (max-width:550px){#root .columns .panel.grid:has(>label.attendance-field){grid-template-columns:minmax(0,1fr);gap:10px}#root .columns .panel.grid:has(>label.attendance-field)>label:has(>input[type=checkbox]){padding-top:2px}
#root .bar.heading.controls:has(>.buttons>.primary){flex-direction:column;align-items:flex-start;gap:8px}
#root .bar.heading.controls:has(>.buttons>.primary)>.buttons{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:minmax(48px,1fr);align-items:stretch;gap:8px;width:100%;min-width:0}
#root .bar.heading.controls:has(>.buttons>.primary)>.buttons>button{box-sizing:border-box;width:100%;min-width:0;min-height:48px;justify-content:center;align-items:center;text-align:center;white-space:normal;line-height:1.25;padding:9px 6px;font-size:14px;gap:6px}
#root .bar.heading.controls:has(>.buttons>.primary)>.buttons>button>svg{flex-shrink:0;width:18px;height:18px}
#root .bar.heading.controls:has(>.buttons>.primary)>.buttons>button:last-child{grid-column:1/-1}
}</style>"""
html = root/'new/index.html'
html.write_text(html.read_text().replace('<div id="root"></div>',css+'<div id="root"></div>'))
print(name,sha,hashlib.sha256(html.read_bytes()).hexdigest())
