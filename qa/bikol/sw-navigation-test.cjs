const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm");
const source=fs.readFileSync(process.argv[2],"utf8");
const origin="http://127.0.0.1:8769",calls=[];
const self={location:{origin}},old={ok:true,label:"OLD"},fresh={ok:true,label:"NETWORK"},cached={ok:true,label:"CURRENT HTML"};
let network="ok",cacheEnabled=true;
const caches={open:async name=>{assert.match(name,/^ward-bikol-review-.*-nav1$/);calls.push("open:"+name);return {match:async req=>{const url=typeof req==="string"?req:new URL(req.url).pathname;calls.push("match:"+url);return cacheEnabled&&url==="/index.html"?cached:cacheEnabled&&url==="/assets/current.js"?{ok:true,label:"CURRENT ASSET"}:undefined}}},match:async()=>{throw Error("global cross-version cache lookup forbidden")}};
const fetch=async (req,options)=>{calls.push(["network",req.url,options]);if(network==="offline")throw Error("offline");if(network==="error")return {ok:false};return fresh};
vm.runInNewContext(source,{self,caches,fetch,URL,Response,Request});
function dispatch(path,mode="navigate",method="GET"){let promise;self.onfetch({request:{url:path.startsWith("http")?path:origin+path,mode,method},respondWith:p=>promise=p});return promise}
(async()=>{
 assert.equal(await dispatch("/"),fresh);assert.equal(calls[0][0],"network");assert.equal(calls[0][2].cache,"reload");assert.equal(calls.length,1);
 network="offline";calls.length=0;assert.equal(await dispatch("/"),cached);assert.equal(calls[0][0],"network");assert.ok(calls.some(x=>String(x).startsWith("open:")));
 network="error";assert.equal(await dispatch("/"),cached);
 cacheEnabled=false;assert.equal((await dispatch("/")).status,503);
 cacheEnabled=true;network="ok";calls.length=0;assert.equal((await dispatch("/assets/current.js","cors")).label,"CURRENT ASSET");assert.equal(calls.some(x=>Array.isArray(x)),false);
 assert.equal(await dispatch("/assets/old-immutable.js","cors"),fresh);
 assert.equal(dispatch("https://example.org/file","cors"),undefined);
 assert.equal(dispatch("/","navigate","POST"),undefined);
 console.log("8 service-worker navigation/cache policy checks passed.");
})().catch(e=>{console.error(e);process.exitCode=1});
