const fs=require("node:fs");
const planner=require("../mobile/planner")({icon:(x)=>x,crypto:require("node:crypto").webcrypto});
const state=planner.initial();state.list=[];state.members=["Synthetic Member"];state.ward="QA only";
const today=new Date();today.setHours(12,0,0,0);
const iso=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
for(let i=0;i<24;i++){const d=new Date(today);d.setDate(d.getDate()+Math.max(1,i));const p=planner.create(i%3,"QA only");Object.assign(p,{day:iso(d),title:"QA Program "+String(i+1).padStart(2,"0"),time:i===0?"09:00":i===1?"11:15":"13:00",attendance:i===0?7:i===1?0:null,archived:false});state.list.push(p);}
fs.writeFileSync("out/ward-program-fixture.json",JSON.stringify(state));fs.writeFileSync("out/ward-program-fixture-meta.json",JSON.stringify({day:state.list[0].day,titles:state.list.map(p=>p.title),records:24}));
