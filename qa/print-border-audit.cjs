// Render the exact production print template with synthetic programs only.
const fs=require("node:fs"),path=require("node:path"),os=require("node:os"),vm=require("node:vm");
const {chromium}=require("playwright");
const root=path.resolve(__dirname,".."), mobile=path.join(root,"mobile"), tmp=fs.mkdtempSync(path.join(os.tmpdir(),"ward-border-"));
const read=n=>fs.readFileSync(path.join(mobile,n),"utf8");
for(const n of ["design.js","print-frame.cjs","paper-typefaces.cjs","paper-header-metrics.cjs"])fs.writeFileSync(path.join(tmp,n),read(n));
fs.writeFileSync(path.join(tmp,"print-logo.js"),'module.exports="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aX1cAAAAASUVORK5CYII=";');
fs.writeFileSync(path.join(tmp,"print-fonts.js"),"module.exports={};");
const src=read("index.js"),art=read("art.js"),a=art.indexOf("export const original"),b=art.indexOf(";\n",a)+1;
if(a<0||b<=a)throw Error("Original symbol not found");
const original=vm.runInNewContext("("+art.slice(a,b).replace("export const original =","").replace(/;\s*$/,"")+")");
const start=src.indexOf("function paperHeaderHtml"),end=src.indexOf("const shortLink",start),e=src.indexOf("const esc ="),f=src.indexOf("function markup(",e);
if(start<0||end<start||e<0||f<e)throw Error("Print renderer boundaries not found");
const pre='const {styleOf,corners,logos,useTwoColumns,churchName,churchLines}=require("./design.js");const PrintFrame=require("./print-frame.cjs"),PaperTypefaces=require("./paper-typefaces.cjs"),{compactHeaderCss}=require("./paper-header-metrics.cjs");\n';
fs.writeFileSync(path.join(tmp,"renderer.cjs"),pre+"const original="+JSON.stringify(original)+";\n"+src.slice(e,f)+src.slice(start,end)+"\nmodule.exports={printable};");
const {printable}=require(path.join(tmp,"renderer.cjs"));
(async()=>{
 const browser=await chromium.launch({args:["--no-sandbox"]}), page=await browser.newPage({viewport:{width:794,height:1123}});
 const out=path.join(root,"border-evidence");fs.mkdirSync(out,{recursive:true});
 let total=0;
 try{
 for(let frame=0;frame<12;frame++)for(const size of ["A4","Letter"])for(const half of [false,true])for(const bg of [false,true])for(const count of [6,42])for(const header of [0,1]){
  const info={title:"Fast & Testimony",ward:"Sample Ward",stake:"Sample Stake",details:"Sunday, January 3, 2027 · 09:00",notice:"",attendance:"",paperStyle:{frame,mark:1,header,columns:0,typography:frame%6}};
  const rows=Array.from({length:count},(_,i)=>({text:"ROW-"+String(i).padStart(3,"0"),html:"<section><b>ROW-"+String(i).padStart(3,"0")+"</b><div>Hymn and assignment</div></section>"}));
  const {html}=await printable("<center><h2>Fast &amp; Testimony</h2></center>"+rows.map(r=>r.html).join(""),size,half,info,{info,rows});
  await page.setContent(html,{waitUntil:"load"});
  await page.pdf({path:path.join(out,[frame,size,half?"half":"full",bg?"bg":"nobg",count,header].join("-")+".pdf"),printBackground:bg,preferCSSPageSize:true});
  total++;
 }
 }finally{await browser.close();}
 console.log("Rendered",total,"production-template PDFs");
})().catch(e=>{console.error(e);process.exitCode=1});
