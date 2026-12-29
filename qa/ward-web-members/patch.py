"""Dedicated Members page overlay for the exact live v6 static Ward Planner.

No data schema or backend changes. Retain prior assets for old cached tabs.
"""
from pathlib import Path
import hashlib,json,sys,re
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
revision='ward-refresh-20261228-6'
next_revision='ward-refresh-20261229-members-1'
old='index-combined-f44e9187c0f0.js'
old_sha='57a3b1b4a14cef608eea1ce33d5574fc0cedd880'
sha1=lambda data:hashlib.sha1(data).hexdigest()
sha256=lambda data:hashlib.sha256(data).hexdigest()
def once(s,before,after):
 assert s.count(before)==1, (before,s.count(before))
 return s.replace(before,after,1)
assert json.loads((root/'ward-release.json').read_text())['revision']==revision
source=(root/'assets'/old).read_bytes()
assert sha1(source)==old_sha
s=source.decode()
s=once(s,'function ne({data:t}){let[u,p]=e.useState(``),','function ne({data:t}){let[wpEditorReturn,wpSetEditorReturn]=e.useState(`home`),')
s=once(s,'Ce=[`Dashboard|Dashboard|Dashboard`,`Programs|Mga Programa|Mga Programa`,`Templates|Mga Template|Mga Template`,`Settings|Mga Setting|Mga Setting`],Te=[`home`,`list`,`templates`,`settings`]','Ce=[`Dashboard|Dashboard|Dashboard`,`Programs|Mga Programa|Mga Programa`,`Templates|Mga Template|Mga Template`,`Settings|Mga Setting|Mga Setting`,`Members|Mga miyembro|Mga miyembro`],Te=[`home`,`list`,`templates`,`settings`,`members`],wpNavOrder=[0,1,2,4,3],wpNavIcons=[ir,gn,sr,aa,mi]')
s=once(s,'function it(e,n=`edit`){ne(e.id),','function it(e,n=`edit`){wpSetEditorReturn(E===`members`?`members`:`home`),ne(e.id),')
s=once(s,'n.jsx(`nav`,{className:"desktop-ward-nav",children:[ir,gn,sr].map((e,t)=>n.jsxs(`button`,{className:B===t?`on`:``,onClick:()=>nt(Te[t]),children:[n.jsx(e,{}),F(Ce[t])]},t))})','n.jsx(`nav`,{className:"desktop-ward-nav",children:wpNavOrder.slice(0,4).map((t,index)=>n.jsxs(`button`,{className:B===t?`on`:``,"aria-current":B===t?"page":undefined,onClick:()=>nt(Te[t]),children:[n.jsx(wpNavIcons[index],{}),F(Ce[t])]},t))})')
s=once(s,'labels:Ce.map(F),active:B,onNavigate:index=>nt(Te[index]),icons:[ir,gn,sr,mi]','labels:wpNavOrder.map(index=>F(Ce[index])),active:wpNavOrder.indexOf(B),onNavigate:index=>nt(Te[wpNavOrder[index]]),icons:wpNavIcons')
s=once(s,'}),B===1&&n.jsxs("button",{type:"button",className:"outline wp-members-button","aria-pressed":u==="members",onClick:()=>p(u==="members"?"":"members"),children:[n.jsx(aa,{}),F("Members|Mga miyembro|Mga miyembro")]})]})}', '})]})}')
s=once(s,'n.jsx(`h2`,{children:F(`My programs|Mga programa ko|Akong mga programa`)}),n.jsxs(`div`,{className:`buttons`,children:[n.jsxs(`button`,{className:`outline`,"aria-pressed":u===`members`,onClick:()=>p(u===`members`?``:`members`),children:[n.jsx(aa,{}),F(`Members|Mga miyembro|Mga miyembro`)]})]})]}),wpControls(),u===`members`&&n.jsx(_a,{d:t,t:F,roles:l,labels:c,save:P,display:D,enter:it}),','n.jsx(`h2`,{children:F(`My programs|Mga programa ko|Akong mga programa`)})]}),wpControls(),')
s=once(s,'wpPagination()]})]}),B===3&&n.jsxs','wpPagination()]})]}),B===4&&n.jsx(_a,{d:t,t:F,roles:l,labels:c,save:P,display:D,enter:it}),B===3&&n.jsxs')
s=once(s,'onClick:()=>nt(ye?`edit`:`home`)','onClick:()=>nt(ye?`edit`:wpEditorReturn)')
s=once(s,'!L&&n.jsxs(`footer`,{children:', '!L&&E!==`home`&&n.jsxs(`footer`,{children:')
s=once(s,'matchMedia("(max-width:767px)")','matchMedia("(max-width:980px)")')
assert 'wp-members-button' not in s
assert 'u===`members`' not in s
assert s.count('n.jsx(_a,{d:t,t:F,roles:l,labels:c,save:P,display:D,enter:it})')==1
asset='index-members-'+sha256(s.encode())[:12]+'.js'
(root/'assets'/asset).write_text(s)
index=root/'index.html';sw=root/'sw.js';metadata=root/'ward-release.json'
for f in [index,sw]:
 content=once(f.read_text(),old,asset)
 content=once(content,revision,next_revision)
 if f==index:
  content=once(content,'@media screen and (max-width:767px){\n #root header .wrap.bar','@media screen and (max-width:980px){\n #root header .wrap.bar')
  # Existing handset-only CSS is unaffected. Keep navigation tidy on desktop.
  content=once(content,'</style>\n<link rel="stylesheet" href="/assets/ward-combined-directory',
    '#root .desktop-ward-nav{gap:4px}\n#root .desktop-ward-nav button[aria-current=page]{font-weight:700}\n</style>\n<link rel="stylesheet" href="/assets/ward-combined-directory')
 f.write_text(content)
metadata.write_text(json.dumps({'revision':next_revision})+'\n')
names=['index.html','sw.js','ward-release.json','assets/'+asset]
with ZipFile(out/'Ward-web-members-review-overlay.zip','w',ZIP_DEFLATED) as zipf:
 for name in names:zipf.write(root/name,'public/'+name)
proof={'scope':'review-only; no production publication','baseDeployment':'dpl_FzGtqXfoUT5CuRtQRFTULVPFpHiU','baseRevision':revision,'candidateRevision':next_revision,'files':[{'path':'public/'+name,'sha1':sha1((root/name).read_bytes())} for name in names], 'overlaySha256':sha256((out/'Ward-web-members-review-overlay.zip').read_bytes())}
(out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
