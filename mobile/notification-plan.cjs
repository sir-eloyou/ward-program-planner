// Android notification schedule: pure, local and bounded. Never include names,
// meeting titles, attendance or program content in the native reminder payload.
const KINDS=["upcoming","ongoing","suggestion","updates"];
const MAX_SCHEDULE=80, DAY=86400000, MINUTE=60000;
const emptyPrefs=()=>Object.fromEntries(KINDS.map(k=>[k,false]));
function prefs(raw){return Object.fromEntries(KINDS.map(k=>[k,raw?.[k]===true]));}
const validId=v=>typeof v==="string"&&v.length>0&&v.length<=128&&!/[\x00-\x1f\uD800-\uDFFF]/.test(v);
function localStart(day,time){
 if(typeof day!=="string"||typeof time!=="string"||!/^\d{4}-\d{2}-\d{2}$/.test(day)||!/^\d{2}:\d{2}$/.test(time))return null;
 const [y,m,d]=day.split("-").map(Number),[h,min]=time.split(":").map(Number);
 if(y<1970||y>2200||m<1||m>12||d<1||d>31||h>23||min>59)return null;
 const date=new Date(y,m-1,d,h,min);
 if(date.getFullYear()!==y||date.getMonth()!==m-1||date.getDate()!==d||date.getHours()!==h||date.getMinutes()!==min)return null;
 return date.getTime();
}
function inQuiet(ts){const h=new Date(ts).getHours();return h>=22||h<7;}
function morning(ts){
 const d=new Date(ts);
 if(d.getHours()>=22)d.setDate(d.getDate()+1);
 d.setHours(7,0,0,0);
 return d.getTime();
}
function adjustQuiet(ts,expiry,kind){
 if(!inQuiet(ts))return ts;
 if(kind==="ongoing")return null;
 const moved=morning(ts);return moved<expiry?moved:null;
}
function schedule(programs,rawPrefs,now=Date.now()){
 const p=prefs(rawPrefs),entries=[],seen=new Set(),valid=[];
 for(const prog of Array.isArray(programs)?programs:[]){
  if(!prog||prog.archived||!validId(prog.id)||seen.has(prog.id))continue;
  seen.add(prog.id);
  const start=localStart(prog.day,prog.time);
  if(start===null||start<=now)continue;
  valid.push({id:prog.id,start});
 }
 valid.sort((a,b)=>a.start-b.start);
 const append=(kind,programId,event,when,expiresAt,suffix)=>{
  const chosen=adjustQuiet(when,expiresAt,kind);
  if(chosen===null||chosen<=now||chosen>=expiresAt)return;
  const key=kind+":"+(programId?encodeURIComponent(programId)+":":"")+event+(suffix?":"+suffix:"");
  if(key.length>512||entries.some(e=>e.kind===kind&&e.programId===programId&&e.when===chosen))return;
  entries.push({key,kind,...(programId?{programId}:{}),when:chosen,expiresAt});
 };
 for(const v of valid){
  if(p.upcoming){
   // Both reminders, subject to quiet hours, expiry and deduplication.
   for(const [suffix,offset] of [["day",DAY],["hour",60*MINUTE]]){
    const at=v.start-offset;if(at>now)append("upcoming",v.id,v.start,at,v.start,suffix);
   }
  }
  if(p.ongoing)append("ongoing",v.id,v.start,v.start,v.start+60*MINUTE);
 }
 if(p.suggestion){
  // Thursday at 6 PM is a gentle weekly reminder only if no upcoming program
  // is scheduled for the next seven days. Keep 12 weeks ahead.
  const d=new Date(now);d.setHours(18,0,0,0);
  d.setDate(d.getDate()+((4-d.getDay()+7)%7));
  if(d.getTime()<=now)d.setDate(d.getDate()+7);
  for(let i=0;i<12;i++,d.setDate(d.getDate()+7)){
   const t=d.getTime(),end=new Date(d);end.setDate(end.getDate()+7);
   if(!valid.some(v=>v.start>=t&&v.start<end.getTime()))append("suggestion",null,t,t,t+DAY);
  }
 }
 entries.sort((a,b)=>a.when-b.when||a.key.localeCompare(b.key));
 return entries.slice(0,MAX_SCHEDULE);
}
function parseState(raw){
 let v;try{v=typeof raw==="string"?JSON.parse(raw):raw}catch{return {allowed:false,prefs:emptyPrefs(),scheduled:[],history:[]}}
 const arr=(value,history)=>!Array.isArray(value)?[]:value.filter(x=>x&&KINDS.includes(x.kind)&&typeof x.key==="string"&&x.key.length<=512&&Number.isFinite(x.when)).slice(0,history?80:MAX_SCHEDULE).map(x=>({
  key:x.key,kind:x.kind,when:x.when,...(validId(x.programId)?{programId:x.programId}:{}),
  ...(history?{read:x.read===true}:{}),...(typeof x.version==="string"&&/^\d+\.\d+\.\d+$/.test(x.version)?{version:x.version}:{}),
  ...(Number.isSafeInteger(x.versionCode)?{versionCode:x.versionCode}:{}),
 }));
 return {allowed:v?.allowed===true,prefs:prefs(v?.prefs),scheduled:arr(v?.scheduled,false),history:arr(v?.history,true)};
}
function parseTap(raw){
 let v;try{v=typeof raw==="string"?JSON.parse(raw):raw}catch{return null}
 if(!v||!KINDS.includes(v.kind)||typeof v.key!=="string"||!v.key||v.key.length>512)return null;
 if((v.kind==="upcoming"||v.kind==="ongoing")&&!validId(v.programId))return null;
 return {key:v.key,kind:v.kind,...(validId(v.programId)?{programId:v.programId}:{})};
}
module.exports={KINDS,MAX_SCHEDULE,emptyPrefs,prefs,localStart,inQuiet,adjustQuiet,schedule,parseState,parseTap};
