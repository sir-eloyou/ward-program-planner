// Exercise the same physical-size SVG and CSS used by the Android print HTML.
const fs=require("node:fs"),path=require("node:path"),{chromium}=require("playwright");
const {printFrames,printFrameCss}=require("./print-frame.cjs");
const out=process.env.WARD_PDF_PROOF||"/tmp/ward-native-frame-proof";
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({headless:true,args:["--no-sandbox"]});
 try {
  const page=await browser.newPage();
  for(const size of ["A4","Letter"])for(const half of [false,true])for(let frame=0;frame<12;frame++){
   const article='<article><h2>Relief Society</h2><p>Opening prayer</p><p>Activity</p><p>Closing prayer</p></article>';
   const html='<!doctype html><html><head><style>@page{size:'+size+' '+(half?"landscape":"portrait")+';margin:10mm}body{margin:0;display:'+(half?"flex":"block")+';gap:3%}article{flex:1;min-width:0;padding:38px 24px;border:2px solid #be9e62;box-sizing:border-box}'+printFrameCss+'</style></head><body>'+printFrames(frame,half,size)+article+(half?article:"")+'</body></html>';
   await page.setContent(html);
   await page.pdf({path:path.join(out,[size,Number(half),frame].join("-")+".pdf"),preferCSSPageSize:true,printBackground:false});
  }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
