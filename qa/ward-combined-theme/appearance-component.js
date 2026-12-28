/* Appearance controls are local-only, never part of program records or backups. */
const wpAppearanceCopy={
 heading:["Appearance","Hitsura","Panagway","Itsura"],
 detail:["Choose how Ward Planner looks on this device.","Piliin ang hitsura ng Ward Planner sa device na ito.","Pilia ang panagway sa Ward Planner niining device.","Pilion an itsura kan Ward Planner sa device na ini."],
 light:["Light","Maliwanag","Hayag","Maliwanag"],dark:["Dark","Madilim","Ngitngit","Madiklom"],system:["System","System","System","System"],
 lightNote:["Bright and clean","Maliwanag at malinis","Hayag ug limpyo","Maliwanag asin malinig"],
 darkNote:["Comfortable at night","Komportable sa gabi","Komportable sa gabii","Komportable sa banggi"],
 systemNote:["Follow device","Sundin ang device","Sunda ang device","Sundan an device"],
 current:["Current theme","Kasalukuyang tema","Kasamtangang tema","Presenteng tema"],
 local:["Saved on this device","Naka-save sa device na ito","Gitipigan niining device","Naka-save sa device na ini"],
 paper:["Printed programs and PDFs stay on white paper.","Mananatiling puti ang papel ng naka-print na programa at PDF.","Puti gihapon ang papel sa na-print nga programa ug PDF.","Puti man giraray an papel kan nai-print na programa asin PDF."]
};
const wpAppearanceLabel=k=>wpAppearanceCopy[k][t.ui]||wpAppearanceCopy[k][0];
const [wpAppearance,setWpAppearance]=e.useState(()=>({preference:window.wardAppearance?.get()||"system",resolved:window.wardAppearance?.resolved()||"light"}));
e.useEffect(()=>{const onChange=evt=>setWpAppearance(evt.detail);window.addEventListener("wardappearancechange",onChange);return()=>window.removeEventListener("wardappearancechange",onChange)},[]);
e.useEffect(()=>me(wpAppearance.resolved==="dark"),[wpAppearance.resolved]);
function wpAppearanceControl(){return n.jsxs("section",{className:"ward-appearance-card","aria-labelledby":"ward-appearance-heading",children:[
 n.jsx("h2",{id:"ward-appearance-heading",children:wpAppearanceLabel("heading")}),
 n.jsx("p",{className:"ward-appearance-description",children:wpAppearanceLabel("detail")}),
 n.jsx("div",{className:"ward-appearance-choices",role:"group","aria-label":wpAppearanceLabel("heading"),children:["light","dark","system"].map(mode=>n.jsxs("button",{type:"button","aria-pressed":wpAppearance.preference===mode,onClick:()=>window.wardAppearance?.set(mode),children:[n.jsx("span",{className:"ward-appearance-icon","aria-hidden":true,children:mode==="light"?"☀":mode==="dark"?"☾":"▣"}),n.jsx("span",{className:"ward-appearance-label",children:wpAppearanceLabel(mode)}),n.jsx("small",{children:wpAppearanceLabel(mode+"Note")})]},mode))}),
 n.jsxs("div",{className:"ward-appearance-current","aria-live":"polite",children:[n.jsxs("div",{children:[n.jsx("b",{children:wpAppearanceLabel("current")}),n.jsx("small",{children:wpAppearanceLabel("local")})]}),n.jsx("span",{children:wpAppearanceLabel(wpAppearance.resolved)})]}),
 n.jsx("p",{className:"ward-appearance-paper-note",children:wpAppearanceLabel("paper")})]})}
