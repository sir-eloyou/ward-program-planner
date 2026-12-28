import {createServer} from "node:http";
import {readFile} from "node:fs/promises";
import path from "node:path";
const root=path.resolve("ward-central-bikol-review/public"),encrypted=new Map();let navBaseline=false;
const types={".html":"text/html",".js":"application/javascript",".css":"text/css",".svg":"image/svg+xml",".png":"image/png",".webp":"image/webp",".woff2":"font/woff2",".ttf":"font/ttf",".webmanifest":"application/manifest+json"};
createServer(async(req,res)=>{
 const u=new URL(req.url,"http://127.0.0.1:8769");
 if(u.pathname==="/.netlify/functions/program"||u.pathname==="/api/program"){
  const id=u.searchParams.get("id");if(!/^[a-f0-9]{64}$/.test(id||""))return res.writeHead(400).end();
  if(req.method==="POST"){let n=0,chunks=[];for await(const c of req){n+=c.length;if(n>210000)return res.writeHead(413).end();chunks.push(c)}encrypted.set(id,Buffer.concat(chunks));return res.writeHead(201).end()}
  if(req.method==="GET"&&encrypted.has(id))return res.writeHead(200,{"Content-Type":"application/octet-stream","Cache-Control":"no-store"}).end(encrypted.get(id))
  return res.writeHead(404).end()
 }
 if(u.pathname==="/__nav_switch"){navBaseline=u.searchParams.get("old")==="1";return res.writeHead(200,{"Content-Type":"text/plain","Cache-Control":"no-store"}).end("ok")}
 if(u.pathname==="/__nav_before"||(navBaseline&&(u.pathname==="/"||u.pathname==="/index.html")))return res.writeHead(200,{"Content-Type":"text/html","Cache-Control":"no-store"}).end(await readFile(path.resolve(root,"../before-nav-index.html")));
 if(navBaseline&&u.pathname==="/sw.js")return res.writeHead(200,{"Content-Type":"application/javascript","Cache-Control":"no-store"}).end(await readFile(path.resolve(root,"../before-nav-sw.js")));
 if(u.pathname==="/__attendance_before")return res.writeHead(200,{"Content-Type":"text/html","Cache-Control":"no-store"}).end(await readFile(path.resolve(root,"../before-attendance-index.html")));
 if(u.pathname==="/__design_before")return res.writeHead(200,{"Content-Type":"text/html","Cache-Control":"no-store"}).end(await readFile(path.resolve(root,"../before-design-index.html")));
 if(u.pathname==="/__baseline")return res.writeHead(200,{"Content-Type":"text/html","Cache-Control":"no-store"}).end(await readFile(path.resolve(root,"../before-index.html")));
 if(req.method!=="GET")return res.writeHead(405).end();
 if(u.pathname==="/api/apk-download-count")return res.writeHead(200,{"Content-Type":"application/json","Cache-Control":"no-store"}).end(JSON.stringify({status:"ok",counts:[{tag:"v0.2.7-rn-preview.1",downloads:2}]}));
 if(u.pathname.startsWith("/api/"))return res.writeHead(404).end();
 const f=path.resolve(root,"."+ (u.pathname==="/"?"/index.html":u.pathname));
 if(!f.startsWith(root+path.sep)){res.writeHead(403).end();return}
 try{const b=await readFile(f);res.writeHead(200,{"Content-Type":types[path.extname(f)]||"application/octet-stream","Cache-Control":"no-store"}).end(b)}
 catch{res.writeHead(404).end()}
}).listen(8769,"127.0.0.1");
