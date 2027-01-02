const assert=require("node:assert/strict");
const {saveDocument}=require("./document-save.cjs");
(async()=>{
 const args={uri:"file:///cache/program.pdf",name:"program.pdf",mime:"application/pdf"};
 let failures=0,seen=[];
 const onFailure=()=>{failures++};
 assert.equal(await saveDocument({...args,native:{save:async(...v)=>{seen=v;return true}},onFailure}),"saved");
 assert.deepEqual(seen,[args.uri,args.name,args.mime]);
 assert.equal(await saveDocument({...args,native:{save:async()=>false},onFailure}),"cancelled");
 assert.equal(failures,0,"cancel must not trigger sharing");
 assert.equal(await saveDocument({...args,native:{save:async()=>{throw Object.assign(Error(),{code:"E_BUSY"})}},onFailure}),"busy");
 assert.equal(failures,0);
 assert.equal(await saveDocument({...args,native:{save:async()=>{throw Error("provider not writable")}},onFailure}),"fallback");
 assert.equal(await saveDocument({...args,native:null,onFailure}),"fallback");
 assert.equal(failures,2);
 console.log("PASS document save, cancellation, busy, provider failure and missing native fallback");
})().catch(e=>{console.error(e);process.exit(1)});
