// Exercise the real reconstructed web UI using synthetic, unsaved programs.
// Requires playwright, Chromium and Poppler (pdftoppm, pdftotext).
const {chromium}=require("playwright"),assert=require("node:assert/strict");
const fs=require("node:fs"),{execFileSync}=require("node:child_process");
const root=process.env.WEB_BASE||"http://127.0.0.1:8765";
const out=process.env.PROOF_DIR||"/tmp/ward-print-web-proof";fs.mkdirSync(out,{recursive:true});
function ppm(file,page){
 const bytes=execFileSync("pdftoppm",["-f",String(page),"-l",String(page),"-r","72","-singlefile",file],{maxBuffer:30e6});
 const m=/^P6\s+(\d+)\s+(\d+)\s+255\s/.exec(bytes.subarray(0,100).toString("ascii"));assert(m);
 return {w:+m[1],h:+m[2],data:bytes.subarray(m[0].length)};
}
function edges({w,h,data},half){
 const blue=(x,y)=>{const p=(y*w+x)*3;return Math.abs(data[p]-41)<10&&Math.abs(data[p+1]-78)<10&&Math.abs(data[p+2]-99)<10};
 const count=(x0,x1,y0,y1)=>{let n=0;for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)if(blue(x,y))n++;return n};
 assert(count(Math.floor(w*.12),Math.floor(w*.88),Math.floor(h*.04),Math.floor(h*.10))>w*.2,"top stroke");
 assert(count(Math.floor(w*.12),Math.floor(w*.88),Math.floor(h*.90),Math.floor(h*.97))>w*.2,"bottom stroke");
 for(const [a,b] of [[.025,.085],[.915,.975]])assert(count(Math.floor(w*a),Math.floor(w*b),Math.floor(h*.15),Math.floor(h*.85))>h*.2,"side stroke");
 if(half)assert(count(Math.floor(w*.46),Math.floor(w*.54),Math.floor(h*.15),Math.floor(h*.85))>h*.3,"half-sheet divider strokes");
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:["--no-sandbox","--disable-webgl"]});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900},serviceWorkers:"block"});
  await page.goto(root);await page.getByRole("button",{name:"Got it"}).click();
  await page.getByRole("button",{name:"Sacrament Meeting"}).click();
  await page.getByRole("button",{name:"Preview & print"}).click();
  await page.locator("#root article:has(.folio)").waitFor();
  for(const half of [false,true])for(const size of ["A4","Letter"]){
   if(half&&!(await page.locator("#root article:has(.folio)").evaluate(e=>e.classList.contains("half"))))await page.getByText("½ page",{exact:true}).click();
   if(!half&&(await page.locator("#root article:has(.folio)").evaluate(e=>e.classList.contains("half"))))await page.getByText("½ page",{exact:true}).click();
   await page.locator("select").filter({has:page.locator("option").filter({hasText:/^A4$/})}).selectOption({label:size});
   await page.locator("#root article:has(.folio)").evaluate(e=>{
    if(e.querySelector("[data-synthetic]"))return;
    for(let i=0;i<70;i++){const row=document.createElement("section");row.dataset.synthetic="1";row.textContent="Synthetic print row "+i+" · sample program item";e.append(row)}
   });
   const file=out+"/"+size+"-"+half+".pdf";
   await page.pdf({path:file,format:size,landscape:half,printBackground:false,preferCSSPageSize:true});
   const info=execFileSync("pdfinfo",[file],{encoding:"utf8"}),pages=Number(/Pages:\s*(\d+)/.exec(info)[1]);
   assert(pages>=1);edges(ppm(file,1),half);edges(ppm(file,pages),half);
   assert(execFileSync("pdftotext",[file,"-"],{encoding:"utf8"}).includes("Synthetic print row 69"));
   console.log("PASS web PDF strokes",size,half?"half":"full",pages+" pages");
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
