"use strict";
// Presentation-only: native Kotlin and signed metadata remain the authority.
const progress=p=>p&&p.stage==="downloading"&&Number.isSafeInteger(p.received)&&Number.isSafeInteger(p.total)&&p.total>0&&p.received>=0&&p.received<=p.total?Math.floor(100*p.received/p.total):null;
function nextProgress(prev,event){
 if(!prev||!["downloading","verifying"].includes(prev.stage)||!event||!["downloading","verifying"].includes(event.stage))return null;
 const {receivedBytes:r,totalBytes:t}=event;
 if(!Number.isSafeInteger(r)||!Number.isSafeInteger(t)||t<=0||t!==prev.total||r<0||r>t||(prev.received!==null&&r<prev.received))return null;
 if(event.stage==="verifying"&&r!==t||prev.stage==="verifying"&&event.stage!=="verifying")return null;
 return {...prev,received:r,stage:event.stage};
}
const phase=s=>s==="verifying"?1:["ready","permission","installer"].includes(s)?2:["downloading","cancelling","network","storage","cancelled"].includes(s)?0:-1;
const support=(stage,reason)=>stage==="integrity"?(/^I[0-7]$/.test(reason||"")?reason:"I0"):({network:"N1",storage:"S1",installerError:"A1"}[stage]||null);
module.exports={progress,nextProgress,phase,support};
