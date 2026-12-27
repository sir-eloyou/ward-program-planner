import {createServer} from "node:http";
import {readFile} from "node:fs/promises";
import path from "node:path";
import api from "../../download-counter-review/api/apk-download-count.mjs";
const root=path.resolve("download-counter-review/public");
const types={".html":"text/html",".js":"application/javascript",".css":"text/css",".svg":"image/svg+xml",".png":"image/png",".webp":"image/webp",".woff2":"font/woff2",".ttf":"font/ttf",".webmanifest":"application/manifest+json"};
createServer(async(req,res)=>{
 const u=new URL(req.url,"http://127.0.0.1:8791");
 if(u.pathname==="/api/apk-download-count"){res.status=function(n){this.statusCode=n;return this};return api(req,res)}
 if(u.pathname==="/__before"||u.pathname==="/__original"){const f=path.resolve("download-counter-review",u.pathname==="/__before"?"before-index.html":"original-index.html");return res.writeHead(200,{"Content-Type":"text/html","Cache-Control":"no-store"}).end(await readFile(f))}
 const f=path.resolve(root,"."+ (u.pathname==="/"?"/index.html":u.pathname));
 if(!f.startsWith(root+path.sep)){res.writeHead(403).end();return}
 try{const b=await readFile(f);res.writeHead(200,{"Content-Type":types[path.extname(f)]||"application/octet-stream","Cache-Control":"no-store"}).end(b)}
 catch{res.writeHead(404).end()}
}).listen(8791,"127.0.0.1");
