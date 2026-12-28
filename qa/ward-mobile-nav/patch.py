from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
ROOT=Path.cwd();OUT=ROOT/'ward-central-bikol-review';PUBLIC=OUT/'public'
prev=json.loads((OUT/'planner-review-manifest.json').read_text())
assert prev['revision']=='37e75b7d3007'
oldrev=prev['revision'];MAIN='index-bikol-planner-'+oldrev+'.js'
modified=(PUBLIC/'assets'/MAIN).read_text()
def one(a,b):
 global modified
 assert modified.count(a)==1,(a,modified.count(a))
 modified=modified.replace(a,b)
# Mobile navigation uses the same route state and icons as the original
# desktop header, with a separate accessible menu visible only on phones.
component='''function WardMobileMenu({labels,active,onNavigate,icons,title}){
 const [open,setOpen]=e.useState(false),root=e.useRef(null),trigger=e.useRef(null);
 const close=(restore=false)=>{setOpen(false);if(restore)trigger.current?.focus()};
 e.useEffect(()=>{
  if(!open)return;
  const items=Array.from(root.current?.querySelectorAll("[role=menuitem]")||[]);
  (items[active]||items[0])?.focus({preventScroll:true});
  const outside=event=>{if(!root.current?.contains(event.target))setOpen(false)};
  const width=matchMedia("(max-width:767px)"),resize=()=>{if(!width.matches)setOpen(false)};
  document.addEventListener("pointerdown",outside);width.addEventListener?.("change",resize);
  return()=>{document.removeEventListener("pointerdown",outside);width.removeEventListener?.("change",resize)};
 },[open]);
 const handleKey=event=>{
  if(event.key==="Escape"){if(open){event.preventDefault();event.stopPropagation();close(true)}return}
  if(!["ArrowDown","ArrowUp","Home","End"].includes(event.key))return;
  event.preventDefault();
  if(!open){setOpen(true);return}
  const items=Array.from(root.current?.querySelectorAll("[role=menuitem]")||[]),current=items.indexOf(document.activeElement);
  if(!items.length)return;
  const next=event.key==="Home"?0:event.key==="End"?items.length-1:(current+(event.key==="ArrowDown"?1:-1)+items.length)%items.length;
  items[next]?.focus();
 };
 return n.jsxs("div",{className:"ward-mobile-menu",ref:root,onKeyDown:handleKey,onBlur:event=>{if(!event.currentTarget.contains(event.relatedTarget))setOpen(false)},children:[
  n.jsx("button",{type:"button",className:"ward-mobile-nav-toggle",ref:trigger,"aria-label":title,"aria-haspopup":"menu","aria-expanded":open,"aria-controls":"ward-mobile-nav-panel",onClick:()=>setOpen(!open),children:n.jsx("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:1.8,strokeLinecap:"round","aria-hidden":true,children:n.jsx("path",{d:open?"M5 5L19 19M19 5L5 19":"M4 6H20M4 12H20M4 18H20"})})}),
  open&&n.jsxs("div",{id:"ward-mobile-nav-panel",className:"ward-mobile-nav-panel",role:"menu","aria-label":title,children:[
   n.jsx("span",{className:"ward-mobile-nav-caption",children:title}),
   ...labels.map((label,index)=>n.jsxs("button",{type:"button",role:"menuitem",tabIndex:-1,"aria-current":index===active?"page":undefined,onClick:()=>{onNavigate(index);close(true)},children:[n.jsx(icons[index],{"aria-hidden":true}),label]},index))
  ]})
 ]});
}
'''
one('function k({value:t,label:a,onSelect:o})',component+'function k({value:t,label:a,onSelect:o})')
one('n.jsx(\u0060nav\u0060,{children:[ir,gn,sr].map','n.jsx(\u0060nav\u0060,{className:"desktop-ward-nav",children:[ir,gn,sr].map')
one('n.jsx(\u0060button\u0060,{"aria-label":F(Ce[3]),onClick:()=>nt(\u0060settings\u0060),children:n.jsx(mi,{size:21})})','n.jsx(\u0060button\u0060,{className:"desktop-ward-settings","aria-label":F(Ce[3]),onClick:()=>nt(\u0060settings\u0060),children:n.jsx(mi,{size:21})}),n.jsx(WardMobileMenu,{labels:Ce.map(F),active:B,onNavigate:index=>nt(Te[index]),icons:[ir,gn,sr,mi],title:F("Navigation menu|Menu ng nabigasyon|Menu sa nabigasyon")})')
one('"Preview controls":','"Navigation menu":"Menu","Preview controls":')
sha=lambda b:hashlib.sha256(b).hexdigest()
rev=sha(modified.encode())[:12]
mapping={MAIN:'index-bikol-nav-'+rev+'.js'}
for k in ('jspdf','html2canvas','index-es','purify'):
 mapping[k+'-bikol-planner-'+oldrev+'.js']=k+'-bikol-nav-'+rev+'.js'
def retarget(s):
 for a,b in mapping.items():s=s.replace(a,b)
 return s
files=[]
for before,after in mapping.items():
 source=modified if before==MAIN else (PUBLIC/'assets'/before).read_text()
 output=retarget(source)
 assert not any(k in output for k in mapping)
 f=PUBLIC/'assets'/after;f.write_text(output);files.append(f)
html=(PUBLIC/'index.html').read_text();sw=(PUBLIC/'sw.js').read_text()
(OUT/'before-nav-index.html').write_text(html)
(OUT/'before-nav-sw.js').write_text(sw)
style='<style id="ward-mobile-nav">'+"\n#root .ward-mobile-menu{display:none}\n@media screen and (max-width:767px){\n #root header .wrap.bar{display:flex;flex-wrap:nowrap;justify-content:space-between;align-items:center;height:auto;min-height:60px;padding:8px 0;gap:8px}\n #root header .brand{flex:0 1 auto;min-width:0;white-space:nowrap}\n #root header .brand img{flex:none}\n #root header .desktop-ward-nav,#root header .desktop-ward-settings{display:none!important}\n #root header .tools{display:flex;align-items:center;justify-content:flex-end;gap:8px;flex:0 0 auto;width:auto}\n #root header .tools .languageToggle,#root header .ward-mobile-nav-toggle{width:44px;height:44px;min-width:44px;min-height:44px;box-sizing:border-box;padding:0;display:flex;justify-content:center;align-items:center;border-radius:12px;background:#ffffff0c;border:1px solid #fff4;color:#fff}\n #root header .tools .languageToggle span,#root header .tools .languageToggle svg:last-child{display:none!important}\n #root header .tools .languageToggle svg:first-child{display:inline-block!important;width:22px;height:22px;color:#fff;flex:none}\n #root .ward-mobile-menu{position:relative;display:block;flex:none}\n #root .ward-mobile-nav-toggle svg{width:24px;height:24px;flex:none}\n #root .ward-mobile-nav-toggle[aria-expanded=true],#root .ward-mobile-nav-toggle:hover{border-color:#e9c588;background:#ffffff1c}\n #root .ward-mobile-nav-toggle:focus-visible{outline:2px solid #f5d492;outline-offset:3px}\n #root .ward-mobile-nav-panel{position:absolute;right:0;top:calc(100% + 9px);z-index:35;width:min(244px,calc(100vw - 24px));padding:7px;border-radius:14px;background:#fff;color:#173651;border:1px solid #dce4e8;box-shadow:0 12px 36px #102d4430}\n #root .ward-mobile-nav-panel .ward-mobile-nav-caption{display:block;color:#577184;letter-spacing:.06em;text-transform:uppercase;padding:8px 12px;font-size:12px;font-weight:700}\n #root .ward-mobile-nav-panel button{display:flex;align-items:center;justify-content:flex-start;gap:12px;width:100%;height:auto;min-height:48px;padding:10px 12px;border:0;border-radius:8px;background:#fff;color:#173651;font-weight:600;text-align:left;white-space:normal;line-height:1.25;overflow-wrap:anywhere}\n #root .ward-mobile-nav-panel button svg{width:22px;height:22px;flex:none}\n #root .ward-mobile-nav-panel button[aria-current=page]{background:#e8f2f9;color:#164e72}\n #root .ward-mobile-nav-panel button[aria-current=page]:after{content:\"\";width:8px;height:8px;border-radius:50%;background:#1b5575;margin-left:auto;flex:none}\n #root .ward-mobile-nav-panel button:hover{background:#f0f6fa}\n #root .ward-mobile-nav-panel button:focus-visible{outline:2px solid #24678d;outline-offset:-2px}\n #root header .tools .languageMenu{z-index:36;right:-52px;max-width:calc(100vw - 24px)}\n}\n@media print{#root .ward-mobile-menu{display:none!important}}\n"+'</style>'
assert '<div id="root"></div>' in html
(PUBLIC/'index.html').write_text(retarget(html).replace('<div id="root"></div>',style+'<div id="root"></div>'))
(PUBLIC/'sw.js').write_text(retarget(sw).replace('ward-bikol-planner-'+oldrev,'ward-bikol-nav-'+rev))
files=[PUBLIC/'index.html',PUBLIC/'sw.js']+files
m=dict(prev)
m.update({'revision':rev,'baseAttendanceRevision':oldrev,'scope':'Mobile header navigation only; existing desktop and all program features unchanged','changed':{str(f.relative_to(OUT)):sha(f.read_bytes()) for f in files}})
(OUT/'mobile-nav-review-manifest.json').write_text(json.dumps(m,indent=2,ensure_ascii=False))
with ZipFile(ROOT/'ward-v027-mobile-nav-review-patch.zip','w',ZIP_DEFLATED) as z:
 for f in files:z.write(f,str(f.relative_to(OUT)))
 z.write(OUT/'mobile-nav-review-manifest.json','mobile-nav-review-manifest.json')
print(json.dumps(m,indent=2))
