// Compatible with the existing browser reader: /#s + 22-char base64url
// AES-128-GCM capability. A six-character public code alone is not safe.
const {gzipSync,strToU8}=require("fflate");
const {gcm}=require("@noble/ciphers/aes");
const {fromByteArray}=require("base64-js");
const SHARE_ORIGIN="https://ward-program-planner.vercel.app";
const b64=a=>fromByteArray(a).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
function publicDocument(d){
  // Whitelist the reader's public document shape. Never carry through local
  // program IDs, member records, private notes, hidden items or backup fields.
  if(!d||typeof d.title!=="string"||typeof d.meta!=="string"||typeof d.script!=="boolean"||
    ![0,1,2,3].includes(d.l)||!Array.isArray(d.rows)||!d.rows.every(r=>Array.isArray(r)&&r.length===2&&r.every(x=>typeof x==="string")))
    throw Error("Invalid share document.");
  // The verified current public reader accepts language 3 (Bikol).
  const {styleOf}=require("./design");
  const paperStyle=styleOf(d);
  const result={paperStyle,title:d.title,meta:d.meta,script:d.script,l:d.l,rows:d.rows.map(r=>[r[0],r[1]])};
  // Optional structured public fields are already present in legacy meta.
  // Bound them and explicitly allowlist fields to exclude local/private values.
  const info=d.paperInfo;
  if(info&&["ward","stake","details"].every(k=>typeof info[k]==="string"&&info[k].length<=8000))
    result.paperInfo={ward:info.ward,stake:info.stake,details:info.details};
  return result;
}
function serializeDocument(d){return strToU8(JSON.stringify(publicDocument(d)))}
function offlineLink(raw,origin=SHARE_ORIGIN){
  if(raw.length>200000)return "";
  const encoded=b64(gzipSync(raw,{mtime:0}));
  return encoded.length<=12000?origin+"/#program-v1="+encoded:"";
}
async function secureProgramLink(raw,{randomBytes,digest,fetchImpl=fetch,origin=SHARE_ORIGIN,timeoutMs=12000}){
  if(raw.length>200000)throw Error("Program too long.");
  // A new key and nonce on each attempt, even in the practically impossible
  // event of a hash collision. Never overwrite an existing snapshot.
  for(let attempt=0;attempt<2;attempt++){
    const key=await randomBytes(16),nonce=await randomBytes(12);
    const hashed=new Uint8Array(await digest(key));
    const id=Array.from(hashed,x=>x.toString(16).padStart(2,"0")).join("");
    const bytes=gcm(key,nonce).encrypt(gzipSync(raw,{mtime:0})),body=new Uint8Array(bytes.length+12);
    body.set(nonce);body.set(bytes,12);
    if(body.length>210000)throw Error("Program too long.");
    const abort=new AbortController(),timer=setTimeout(()=>abort.abort(),timeoutMs);
    try{
      const r=await fetchImpl(origin+"/.netlify/functions/program?id="+id,{
        method:"POST",body:body.buffer,headers:{"Content-Type":"application/octet-stream",Origin:origin},signal:abort.signal,
      });
      if(r.status===409&&attempt===0)continue;
      if(r.status!==201)throw Error("Short link unavailable.");
      return origin+"/#s"+b64(key);
    }finally{clearTimeout(timer);}
  }
  throw Error("Short link unavailable.");
}
module.exports={SHARE_ORIGIN,publicDocument,serializeDocument,offlineLink,secureProgramLink};
