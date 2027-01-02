// Review-only: use a fresh browser context and synthetic program.
const {chromium}=require("playwright"),assert=require("node:assert/strict"),fs=require("node:fs");
const out=process.env.PROOF_DIR||"/tmp/ward-border-choice-proof";fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:["--no-sandbox"]});
 try{
  for(const width of [390,768,1366]){
   const page=await browser.newPage({viewport:{width:1366,height:900},serviceWorkers:"block",acceptDownloads:true});
   const errors=[];page.on("pageerror",e=>errors.push(e.message));
   await page.goto(process.env.WEB_BASE||"http://127.0.0.1:8765");
   await page.getByRole("button",{name:"Got it"}).click();
   await page.getByRole("button",{name:"Sacrament Meeting"}).click();
   await page.getByRole("button",{name:"Preview & print"}).click();
   await page.locator("#root article:has(.folio)").waitFor();
   await page.setViewportSize({width,height:900});
   await page.getByRole("button",{name:"Design",exact:true}).click();
   await page.getByRole("tab",{name:"Border"}).click();
   if(width===390){
    const options=page.locator(".paper-picker-grid button");
    assert.equal(await options.count(),12);
    for(let frame=0;frame<12;frame++){
     await options.nth(frame).click();
     const side=await page.locator("#root .folio.frame-"+frame).evaluate(el=>{
      const s=getComputedStyle(el);return [s.borderLeftWidth,s.borderRightWidth,s.borderLeftStyle,s.borderRightStyle];
     });
     assert.notEqual(side[0],"0px","left "+frame);assert.notEqual(side[1],"0px","right "+frame);
     assert.equal(side[2],"solid","left "+frame);assert.equal(side[3],"solid","right "+frame);
     await page.getByRole("button",{name:/Print \/ PDF/}).click();
     const d=page.getByRole("dialog",{name:"Print or save PDF"}),a=d.getByRole("link",{name:"Download PDF"});
     await a.waitFor({timeout:60000});const downloading=page.waitForEvent("download");await a.click();
     await (await downloading).saveAs(out+"/frame-"+frame+".pdf");
     await d.getByRole("button",{name:"Close"}).click();
    }
    console.log("PASS all 12 screen borders and downloadable PDFs");
   }
   await page.getByRole("button",{name:/Gold ribbon/i}).click();
   const borders=await page.locator("#root .folio.frame-9").evaluate(el=>{
    const s=getComputedStyle(el);return [s.borderLeftWidth,s.borderRightWidth,s.borderLeftStyle,s.borderRightStyle];
   });
   assert.notEqual(borders[0],"0px");assert.notEqual(borders[1],"0px");assert.equal(borders[2],"solid");assert.equal(borders[3],"solid");
   await page.evaluate(()=>{window.__printCalls=0;window.print=()=>window.__printCalls++});
   await page.getByRole("button",{name:/Print \/ PDF/}).click();
   const dialog=page.getByRole("dialog",{name:"Print or save PDF"});await dialog.waitFor();
   const link=dialog.getByRole("link",{name:"Download PDF"});await link.waitFor({timeout:60000});
   const downloading=page.waitForEvent("download");await link.click();const file=await downloading;
   const target=out+"/full-"+width+".pdf";await file.saveAs(target);
   assert(fs.readFileSync(target).subarray(0,4).equals(Buffer.from("%PDF")));
   await page.screenshot({path:out+"/dialog-"+width+".png"});
   await dialog.getByRole("button",{name:"Browser print"}).click();
   assert.equal(await page.evaluate(()=>window.__printCalls),1);
   assert.deepEqual(errors,[]);
   console.log("PASS",width,"four-sided ribbon, PDF download and browser print");await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
