"""Apply a narrowly scoped patch to the verified December 26 production bundle.
The original TypeScript checkout has not yet been recovered; this is a reproducible
preview, not a substitute for the original source. All other production assets unchanged.
"""
from pathlib import Path
import hashlib
base=Path('baseline/index-3JL4o8XR.js')
s=base.read_text()
def replace(a,b):
 global s
 if s.count(a)!=1: raise RuntimeError(f'Unexpected baseline: {a[:90]}, matches={s.count(a)}')
 s=s.replace(a,b,1)
replace('function ot(e){at({...structuredClone(e),id:m(),day:e.k<2?y():g(),archived:!1})}',
'function ot(e){at({...structuredClone(e),id:m(),day:e.k<2?y():g(),archived:!1,attendance:null})}')
replace('t.templates.push({...structuredClone(I),title:e})','t.templates.push({...structuredClone(I),title:e,attendance:null})')
replace('function ct(e,i){',
'''function attendanceValue(p){return Number.isSafeInteger(p.attendance)&&p.attendance>=0&&p.attendance<=999999?p.attendance:null}
function attendanceField(p){return n.jsxs(`label`,{className:`attendance-field`,children:[F(`Attendance (actual headcount)|Dumalo (aktuwal na bilang)|Mitambong (aktuwal nga ihap)`),n.jsx(`input`,{type:`text`,inputMode:`numeric`,pattern:`[0-9]*`,maxLength:6,placeholder:F(`Not recorded|Hindi pa naitala|Wala pa matala`),value:attendanceValue(p)??``,onChange:e=>{let v=e.target.value;if(!/^[0-9]{0,6}$/.test(v)){e.target.setCustomValidity(F(`Enter a whole non-negative number.|Maglagay ng buong numerong hindi negatibo.|Isulat ang dili negatibong tibuok numero.`));e.target.reportValidity();return}e.target.setCustomValidity(``);p.attendance=v===``?null:Number(v);P()}}),n.jsx(`small`,{className:`fieldHelp`,children:F(`Leave blank until counted. Zero is a recorded count. Saved privately on this device.|Iwang blangko hangga't hindi nabibilang. Ang zero ay naitalang bilang. Lokal at pribado ang imbakan.|Biyai nga blangko hangtod maihap. Ang zero usa ka natala nga ihap. Pribado sa device.`)})]})}
function ct(e,i){''')
replace('ht.length===0&&n.jsx(`div`,{className:`panel`,children:F(`No programs here yet.',
'''ht.length>0&&n.jsxs(`div`,{className:`panel attendance-overview`,children:[n.jsx(`strong`,{children:F(`Attendance summary|Buod ng dumalo|Sumada sa mitambong`)}),n.jsxs(`div`,{children:[n.jsx(`span`,{children:F(`Total attendances|Kabuuang pagdalo|Kinatibuk-ang pagtambong`)+`: `+ht.reduce((sum,p)=>sum+(attendanceValue(p)??0),0)}),n.jsx(`span`,{children:ht.filter(p=>attendanceValue(p)!==null).length+`/`+ht.length+` `+F(`programs recorded|programang naitala|programang natala`)})]})]}),ht.length===0&&n.jsx(`div`,{className:`panel`,children:F(`No programs here yet.''')
replace('e.ward&&` · `+e.ward]})]}),n.jsxs(`div`,{className:`buttons`,children:[n.jsx(`button`,{className:`outline`,\"aria-label\":an',
'''e.ward&&` · `+e.ward]}),n.jsx(`small`,{className:`attendance-status`,children:attendanceValue(e)===null?F(`Attendance: not recorded|Dumalo: hindi pa naitala|Mitambong: wala pa matala`):F(`Attendance|Dumalo|Mitambong`)+`: `+attendanceValue(e)})]}),n.jsxs(`div`,{className:`buttons`,children:[n.jsx(`button`,{className:`outline\",\"aria-label\":an'''.replace('className:`outline\"','className:`outline`'))
replace('st(I,`duration`,`Meeting length (min)|Tagal (min)|Gidugayon (min)`,`number`),',
'st(I,`duration`,`Meeting length (min)|Tagal (min)|Gidugayon (min)`,`number`),attendanceField(I),')
# Startup advisory and contact attribution (requested by Angelo).
replace('function ne({data:t}){','''function PlannerAdvisory({children}){let d=e.useRef(null),[show,setShow]=e.useState(()=>{try{return sessionStorage.getItem(`ward-planner-advisory-v1`)!==`accepted`}catch{return true}});e.useEffect(()=>{if(show&&d.current&&!d.current.open)d.current.showModal()},[show]);function dismiss(){try{sessionStorage.setItem(`ward-planner-advisory-v1`,`accepted`)}catch{}d.current?.close();setShow(!1)}return n.jsxs(n.Fragment,{children:[children,show&&n.jsxs(`dialog`,{ref:d,className:`planner-advisory`,"aria-labelledby":`planner-advisory-title`,onCancel:e=>{e.preventDefault();dismiss()},children:[n.jsx(`img`,{src:`/icon.svg`,width:44,height:44,alt:``}),n.jsx(`h2`,{id:`planner-advisory-title`,children:`Independent and unofficial app`}),n.jsx(`p`,{children:`Ward Program Planner is an independent, unofficial planning tool. It is not affiliated with, endorsed by, or an official app of The Church of Jesus Christ of Latter-day Saints.`}),n.jsx(`button`,{className:`primary`,autoFocus:!0,onClick:dismiss,children:`Got it`})]})]})}
function ne({data:t}){''')
replace('F(`Stored on this device · Unofficial planning tool|Lokal na imbakan · Di-opisyal na kasangkapan|Gitipigan dinhi · Dili opisyal nga himan`)]})',
'''n.jsxs(`div`,{className:`planner-footer-contact`,children:[n.jsx(`div`,{children:F(`Stored on this device · Unofficial planning tool|Lokal na imbakan · Di-opisyal na kasangkapan|Gitipigan dinhi · Dili opisyal nga himan`)}),n.jsx(`strong`,{children:`Vibecoded by Angelo Caringal`}),n.jsxs(`div`,{children:[`For issues, problems, or suggestions, please email `,n.jsx(`a`,{href:`mailto:angelobcaringal@gmail.com`,children:`angelobcaringal@gmail.com`})]}),n.jsx(`a`,{href:`https://github.com/sir-eloyou/ward-program-planner`,target:`_blank`,rel:`noopener noreferrer`,children:`GitHub project repository`})]})]})''')
replace('render(n.jsx(ll,{}))','render(n.jsx(PlannerAdvisory,{children:n.jsx(ll,{})}))')
replace('render(n.jsx(ne,{data:e||{id:1,ui:0,read:0,print:0,ward:``,members:[],list:[x(0)],templates:[]}}))','render(n.jsx(PlannerAdvisory,{children:n.jsx(ne,{data:e||{id:1,ui:0,read:0,print:0,ward:``,members:[],list:[x(0)],templates:[]}})}))')
out=Path('public/assets/index-3JL4o8XR.js')
out.write_text(s)
css=Path('public/assets/index-DF-UVCUi.css')
marker='/* attendance preview */'
old=css.read_text().split(marker)[0]
css.write_text(old+marker+'''
.attendance-field small{display:block;line-height:1.45;margin-top:5px;font-weight:400}
.attendance-status{display:block;color:#315b70;margin-top:4px;line-height:1.45}
.attendance-overview{margin:0 0 14px;padding:12px 16px;display:flex;flex-direction:column;gap:7px}
.attendance-overview>div{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:.94rem}
.planner-advisory{max-inline-size: min(440px,calc(100vw - 40px));border:1px solid #c5d2da;border-radius:16px;background:#fff;color:#153650;padding:24px;box-shadow:0 20px 60px #15365040}
.planner-advisory::backdrop{background:#15365088}
.planner-advisory h2{margin:12px 0 8px;font-size:1.4rem}
.planner-advisory p{line-height:1.6;margin-block:12px}
.planner-advisory button{min-height:44px;min-width:100%;margin-top:8px}
.planner-footer-contact{display:flex;flex-direction:column;gap:5px;text-align:center;overflow-wrap:anywhere}
.planner-footer-contact a{color:inherit;text-decoration:underline}

''')
sw=Path('public/sw.js')
old=Path('baseline/sw.js').read_text()
sw.write_text(old.replace('1798251665866','1798346500000'))
print('Baseline SHA-256',hashlib.sha256(base.read_bytes()).hexdigest())
