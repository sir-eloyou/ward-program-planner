const {chromium,webkit}=require("playwright");
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const base="https://ward-program-planner.vercel.app";
const old=path.resolve("ward-web-hymn/old");
const changed=path.resolve("ward-web-hymn/new");
const out=path.resolve("ward-web-hymn/evidence");
fs.mkdirSync(out,{recursive:true});
const summary=[];
async function click(p,name){await p.getByRole("button",{name,exact:true}).first().click({timeout:15000})}
async function fixture(browser,version,profile){
 const candidate=version==="after";
 const ctx=await browser.newContext({viewport:{width:profile.width,height:profile.height},isMobile:profile.mobile,hasTouch:profile.mobile,deviceScaleFactor:1,serviceWorkers:"block"});
 // Only the exact captured public site is allowed. Serve local source/patch
 // bytes in the browser, never write user data or submit a sharing request.
 const root=candidate?changed:old;
 const script=fs.readdirSync(path.join(root,"assets")).find(n=>n.endsWith(".js"));
 await ctx.route("**/*",async r=>{
  const u=new URL(r.request().url());
  if(u.origin!==base)return r.abort();
  if(u.pathname==="/church-symbol.png")return r.fulfill({path:path.resolve("ward-web-hymn/old/church-symbol.png"),contentType:"image/png"});
  if(u.pathname==="/")return r.fulfill({path:path.join(root,"index.html"),contentType:"text/html"});
  if(u.pathname==="/assets/index-rn-download-3ffe56383d5e.js"||u.pathname==="/assets/"+script)return r.fulfill({path:path.join(root,"assets",script),contentType:"application/javascript"});
  if(r.request().method()!=="GET")return r.abort();
  return r.continue();
 });
 const p=await ctx.newPage();const errors=[];p.on("pageerror",e=>errors.push(String(e)));
 const pre=profile.name+"-"+version;
 try{
  await p.goto(base+"/",{waitUntil:"domcontentloaded",timeout:60000});
  await p.getByRole("button",{name:"Got it",exact:true}).click({timeout:20000});
  await click(p,"Sacrament Meeting");
  const panel=p.locator(".columns .panel.grid:has(>label.attendance-field)").first();
  await panel.waitFor({state:"visible",timeout:15000});
  await p.evaluate(()=>document.fonts.ready);
  const logo=p.locator("article img[src*='church-symbol.png']").first();
  await logo.waitFor({state:"visible",timeout:15000});
  await logo.evaluate(async img=>{await img.decode();if(!img.complete||img.naturalWidth!==300||img.naturalHeight!==600)throw Error("Original program symbol not decoded");});
  await p.screenshot({path:path.join(out,pre+"-editor.png")});
  const geometry=await panel.evaluate(el=>{
   const rect=e=>{const r=e.getBoundingClientRect();return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height}};
   const d=el.querySelector("input[type=date]"),t=el.querySelector("input[type=time]"),a=el.querySelector(".attendance-field small"),sel=[...el.querySelectorAll("select")][0],c=el.querySelector("input[type=checkbox]");
   return {date:rect(d),time:rect(t),dateLabel:rect(d.closest("label")),timeLabel:rect(t.closest("label")),helper:rect(a),helperText:a.textContent.trim(),style:rect(sel),checkbox:rect(c),panel:rect(el),viewport:innerWidth,document:document.documentElement.scrollWidth};
  });
  const toolbar=await p.locator(".bar.heading.controls:has(>.buttons>.primary)").first().evaluate(el=>{const r=e=>{const b=e.getBoundingClientRect();return{left:b.left,right:b.right,top:b.top,bottom:b.bottom,width:b.width,height:b.height}};return{group:r(el.querySelector(".buttons")),buttons:[...el.querySelectorAll(".buttons>button")].map(b=>({label:b.innerText,...r(b)}))};});
  summary.push({profile:profile.name,version,geometry,toolbar});
  assert.match(geometry.helperText,/Leave blank until counted/);
  if(candidate){
   if(profile.width<=550){const [share,preview,conduct]=toolbar.buttons;assert.equal(toolbar.buttons.length,3);assert.ok(Math.abs(share.width-preview.width)<=1,"Share/Preview unequal");assert.ok(Math.abs(share.top-preview.top)<=1&&Math.abs(share.height-preview.height)<=1,"first toolbar row uneven");assert.ok(share.height>=48&&preview.height>=48&&conduct.height>=48,"toolbar tap height");assert.ok(Math.abs(conduct.height-share.height)<=1,"Conduct height differs");assert.ok(Math.abs(conduct.left-share.left)<=1&&Math.abs(conduct.right-preview.right)<=1,"Conduct not stretching full row");assert.ok(Math.abs(share.left-toolbar.group.left)<=1&&Math.abs(preview.right-toolbar.group.right)<=1,"toolbar not stretched");assert.ok(preview.left-share.right>=7&&conduct.top-share.bottom>=7,"toolbar gap too tight");}
   for(const key of ["date","time"]){const c=geometry[key],l=geometry[key+"Label"];assert.ok(c.left>=l.left-1&&c.right<=l.right+1,key+" overflows its column "+JSON.stringify(geometry));}
   assert.ok(Math.abs(geometry.date.width-geometry.time.width)<=2,"date/time width differs");
   if(Math.abs(geometry.date.top-geometry.time.top)<5)assert.ok(geometry.time.left-geometry.date.right>=8,"date/time seam gap too small");
   assert.ok(geometry.document<=geometry.viewport+2,"page horizontal overflow");
   assert.ok(geometry.style.top-geometry.helper.bottom<70,"excessive helper/next-row spacing");
  }
  if(!profile.full)return;
  const hymn=p.locator("summary").filter({hasText:"Opening hymn"}).first();
  await hymn.click({timeout:10000});
  const section=hymn.locator("..");
  await section.getByRole("button",{name:"Tagalog",exact:true}).click();
  await section.locator("input[type=search]").fill("katotohanan ng diyos");
  await section.locator("button.hymnResult").filter({hasText:"Katotohanan ng Diyos"}).first().click();
  await p.screenshot({path:path.join(out,pre+"-hymn-selected.png")});
  if(candidate)assert.ok(await section.getByText("Selected output edition: Tagalog",{exact:true}).isVisible());
  await click(p,"Preview & print");
  let article=p.locator("article").first();
  await article.waitFor({state:"visible"});
  for(const mode of ["Script","Agenda","Handout"]){
   await click(p,mode);const contents=await article.innerText();
   const expected=candidate?"Katotohanan ng Diyos":"Truth Eternal";
   const expectedNumber=candidate?"11":"4";
   assert.ok(contents.includes(expected),"expected selected edition missing "+mode+" "+contents);
   assert.ok(contents.includes(expectedNumber),"expected matching hymn number missing "+mode);
   if(candidate)assert.ok(!contents.includes("Truth Eternal"),"selected hymn silently substituted");
   if(mode==="Script")assert.ok(contents.includes("hymn number "+expectedNumber),"program wording lost English");
   await article.screenshot({path:path.join(out,pre+"-"+mode.toLowerCase()+".png")});
   summary.push({profile:profile.name,version,mode,contents});
  }
  if(candidate&&profile.browser==="chromium"){
   await p.pdf({path:path.join(out,"mixed-hymn-after.pdf"),format:"A4",printBackground:true});
  }
  assert.equal(errors.length,0,errors.join("\n"));
 } finally{await ctx.close();fs.writeFileSync(path.join(out,"results.json"),JSON.stringify(summary,null,2));}
}
(async()=>{
 const cases=[{name:"iphone-320",width:320,height:740,mobile:true,browser:"webkit",full:false},{name:"ipad-1024",width:1024,height:1366,mobile:true,browser:"webkit",full:true},{name:"ipad-768",width:768,height:1024,mobile:true,browser:"webkit",full:true},{name:"iphone-390",width:390,height:844,mobile:true,browser:"webkit",full:false},{name:"desktop-1440",width:1440,height:900,mobile:false,browser:"chromium",full:true}];
 const errors=[];
 for(const profile of cases){
  const browser=await (profile.browser==="webkit"?webkit:chromium).launch({headless:true});
  try{for(const version of ["before","after"]){try{await fixture(browser,version,profile)}catch(e){errors.push(profile.name+" "+version+": "+e.stack);console.error(errors.at(-1))}}}finally{await browser.close()}
 }
 fs.writeFileSync(path.join(out,"errors.json"),JSON.stringify(errors,null,2));
 assert.equal(errors.length,0,errors.join("\n"));
 console.log("PASS real isolated WebKit and Chromium screens, geometry and mixed-language outputs");
})().catch(e=>{console.error(e);process.exitCode=1});
