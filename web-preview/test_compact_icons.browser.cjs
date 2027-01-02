// Browser review of navigation semantics and icon-only sizing on real screens.
const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:["--no-sandbox","--disable-webgl"]});
 try{
  for(const width of [390,768,1366]){
   const page=await browser.newPage({viewport:{width,height:900},serviceWorkers:"block"});
   await page.route("**/api/**",r=>r.fulfill({status:503,body:"{}"}));
   await page.goto(process.env.WEB_BASE||"http://127.0.0.1:8765");
   await page.getByRole("button",{name:"Got it"}).click();
   await page.getByRole("button",{name:"Sacrament Meeting"}).click();
   const back=page.locator('[data-ward-icon-action="back"]').first();
   await back.waitFor();assert.match(await back.getAttribute("aria-label"),/Back/i);
   const size=await back.boundingBox();assert(size.width>=44&&size.height>=44);
   assert(await back.evaluate(el=>getComputedStyle(el,"::before").maskImage!=="none"));
   await page.getByRole("button",{name:/^Preview(?: & print)?$/i}).click();
   await page.getByRole("button",{name:"Share"}).click();
   const close=page.getByRole("button",{name:"Close",exact:true}).first();
   await close.waitFor({timeout:3000});assert.match(await close.getAttribute("aria-label"),/Close|Isara|Sirad/i);
   await close.click();
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
   await page.close();console.log("PASS compact Back/Close controls",width);
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
