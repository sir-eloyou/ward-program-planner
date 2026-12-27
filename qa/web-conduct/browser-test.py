import json,pathlib,subprocess,re,datetime,hashlib
from playwright.sync_api import sync_playwright,expect
OUT=pathlib.Path("conduct-evidence");OUT.mkdir(exist_ok=True)
ORIGIN="http://127.0.0.1:8793"
WIDTHS=[(320,760),(390,844),(768,1024),(1366,900)]
RESULT={}
def btn(page,name):return page.get_by_role("button",name=name,exact=True).first
def editor(context,route,native_share=True):
 page=context.new_page();errors=[];external=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 def filter(r):
  if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:") or r.request.url.startswith("blob:"):r.continue_()
  else:external.append(r.request.url);r.abort()
 page.route("**/*",filter)
 if native_share:
  page.add_init_script("""Object.defineProperty(navigator,'share',{configurable:true,value:async data=>{window.__qaShare=data.files?{files:Array.from(data.files).map(f=>({name:f.name,type:f.type,size:f.size}))}:{url:data.url,text:data.text}}});Object.defineProperty(navigator,'canShare',{configurable:true,value:()=>true})""")
 else:page.add_init_script("Object.defineProperty(navigator,'share',{configurable:true,value:undefined});Object.defineProperty(navigator,'canShare',{configurable:true,value:()=>false})")
 page.clock.install(time=datetime.datetime(2026,12,27,9,0,0,tzinfo=datetime.timezone.utc))
 page.goto(ORIGIN+route,wait_until="networkidle")
 if btn(page,"Got it").count():btn(page,"Got it").click()
 btn(page,"Sacrament Meeting").click()
 page.get_by_label("Title",exact=True).fill("QA Conduct and Share")
 page.get_by_label("Meeting length (min)",exact=True).fill("60")
 return page,errors,external
def capture(page,prefix):
 page.evaluate("async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images).map(i=>i.decode().catch(()=>{})))}")
 page.screenshot(path=str(OUT/(prefix+".png")),full_page=False)
def secs(text):
 h,m,s=map(int,text.strip().split(":"));return h*3600+m*60+s
def conduct_geometry(page):
 return page.evaluate("""()=>{
 let live=document.querySelector('.live'),card=live.querySelector('.conductTimer'),clock=card.querySelector('.conductClock'),reset=card.querySelector('.conductReset'),mid=card.querySelector('.conductRemaining'),svg=mid.querySelector('svg'),count=mid.querySelector('.conductCountdown'),end=mid.querySelector('.conductEnd');
 const box=e=>{let r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
 return {w:innerWidth,scroll:document.documentElement.scrollWidth,liveScroll:live.scrollWidth,liveWidth:live.clientWidth,card:box(card),clock:box(clock),reset:box(reset),mid:box(mid),svg:box(svg),count:box(count),end:box(end)}
 }""")
def conduct(page,case,after):
 btn(page,"Conduct").click();expect(page.locator(".live .timer")).to_be_visible()
 page.clock.run_for(2200)
 capture(page,case+"-light")
 if not after:return
 timer=page.locator(".live .conductTimer");expect(timer).to_be_visible()
 expect(timer.locator(".conductRemainingLabel")).to_have_text("Remaining")
 geom=conduct_geometry(page)
 assert geom["scroll"]<=geom["w"]+2 and geom["liveScroll"]<=geom["liveWidth"]+2,(case,geom)
 assert geom["clock"]["right"]<=geom["reset"]["x"]+1 and abs(geom["clock"]["y"]-geom["reset"]["y"])<=2
 assert geom["clock"]["x"]>=geom["card"]["x"] and geom["reset"]["right"]<=geom["card"]["right"]+1
 assert geom["mid"]["y"]>=geom["clock"]["bottom"] and geom["svg"]["right"]<=geom["count"]["x"]+1 and geom["end"]["y"]>=geom["count"]["bottom"]
 assert geom["reset"]["h"]>=44 and geom["clock"]["h"]>=44
 assert abs(geom["mid"]["x"]+geom["mid"]["w"]/2-(geom["card"]["x"]+geom["card"]["w"]/2))<=2
 before=secs(timer.locator(".conductCountdown").inner_text())
 top=float(timer.locator(".conductSandTop").get_attribute("height"))
 bottom=float(timer.locator(".conductSandBottom").get_attribute("height"))
 page.clock.run_for(3100)
 now=secs(timer.locator(".conductCountdown").inner_text())
 assert before-now>=2 and secs(timer.locator(".conductElapsed").inner_text())>=3
 assert float(timer.locator(".conductSandTop").get_attribute("height"))<top and float(timer.locator(".conductSandBottom").get_attribute("height"))>bottom
 assert timer.locator(".conductSandStream").evaluate("e=>getComputedStyle(e).animationName")=="ward-timer-sand"
 page.emulate_media(reduced_motion="reduce")
 assert timer.locator(".conductSandStream").evaluate("e=>getComputedStyle(e).animationName")=="none"
 assert timer.locator(".conductSandTop").evaluate("e=>getComputedStyle(e).transitionDuration")=="0s"
 page.emulate_media(reduced_motion="no-preference")
 btn(page,"Reset").click()
 assert secs(timer.locator(".conductElapsed").inner_text())<=1
 assert secs(timer.locator(".conductCountdown").inner_text())>=3599
 page.clock.fast_forward(3602000)
 expect(timer).to_have_attribute("data-timer-phase","overtime")
 expect(timer.locator(".conductRemainingLabel")).to_have_text("Over time")
 assert secs(timer.locator(".conductCountdown").inner_text())>=1
 assert not timer.locator(".conductSandStream").evaluate("e=>e.classList.contains('running')")
 btn(page,"Reset").click();expect(timer).to_have_attribute("data-timer-phase","remaining")
 controls=page.locator(".live > .bar:first-child > .buttons > button")
 assert controls.count()==4
 controls.nth(2).click();expect(page.locator(".live.night")).to_be_visible()
 capture(page,case+"-dark")
 assert timer.evaluate("e=>getComputedStyle(e).backgroundColor")!="rgb(255, 255, 255)"
 controls.nth(3).click()
 page.wait_for_function("document.fullscreenElement !== null")
 capture(page,case+"-dark-fullscreen")
 controls.nth(3).click()
 page.wait_for_function("document.fullscreenElement === null")
 controls.nth(2).click()
 btn(page,"Teleprompter").click();expect(page.locator(".prompter")).to_be_visible();expect(timer).to_be_visible()
 capture(page,case+"-teleprompter")
 btn(page,"Sections").click();expect(page.locator(".prompter")).not_to_be_visible();expect(timer).to_be_visible()
 RESULT[case]={"geometry":geom,"tick":True,"sandProgress":True,"reset":True,"overtime":True,"reducedMotion":True,"dark":True,"fullscreen":True,"teleprompter":True}
def share_geom(page):
 return page.evaluate("""()=>{
 let g=document.querySelector('.share .shareActions');let box=e=>{let r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom,text:e.textContent.trim()}};
 return {grid:box(g),buttons:Array.from(g.querySelectorAll(':scope > button')).map(box),scroll:g.scrollWidth,width:g.clientWidth}
 }""")
def check_share_geo(g,width,count):
 b=g["buttons"];assert len(b)==count and all(x["h"]>=44 for x in b),(width,g)
 assert g["scroll"]<=g["width"]+2,(width,g)
 rows={}
 for x in b:rows.setdefault(round(x["y"]),[]).append(x)
 for row in rows.values():
  assert abs(row[0]["x"]-g["grid"]["x"])<=2 and abs(row[-1]["right"]-g["grid"]["right"])<=2,(width,row,g)
  if len(row)>1:assert max(x["w"] for x in row)-min(x["w"] for x in row)<=2
 if width<=600:
  assert all(len(row)==2 for row in list(rows.values())[:-1])
  if count%2:assert len(list(rows.values())[-1])==1
 else:assert len(rows)==1,(width,g)
def open_share(page):
 btn(page,"Share").click();expect(page.locator("dialog.share")).to_be_visible()
 expect(btn(page,"PDF")).to_be_enabled(timeout=20000)
def pdf_download(page,path):
 with page.expect_download(timeout=20000) as d:btn(page,"PDF").click()
 d.value.save_as(str(path))
 assert path.read_bytes().startswith(b"%PDF")
 body=subprocess.check_output(["pdftotext",str(path),"-"],text=True)
 assert "QA Conduct and Share" in body,body
 return body
def raster(pdf):
 prefix=pdf.parent/("print-raster-"+pdf.stem)
 subprocess.run(["pdftoppm","-r","100","-png",str(pdf),str(prefix)],check=True)
 return [hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(prefix.parent.glob(prefix.name+"-*.png"))]
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width,height in WIDTHS:
  for kind,route in [("before","/__before"),("after","/")]:
   context=browser.new_context(viewport={"width":width,"height":height},service_workers="block",accept_downloads=True,timezone_id="UTC")
   context.grant_permissions(["clipboard-read","clipboard-write"])
   page,errors,external=editor(context,route)
   conduct(page,f"{kind}-conduct-{width}",kind=="after")
   assert not errors+external,(kind,width,errors,external)
   context.close()
   context=browser.new_context(viewport={"width":width,"height":height},service_workers="block",accept_downloads=True,timezone_id="UTC")
   context.grant_permissions(["clipboard-read","clipboard-write"])
   page,errors,external=editor(context,route)
   open_share(page);expect(btn(page,"Share PDF")).to_be_visible(timeout=20000)
   geom=share_geom(page);capture(page,f"{kind}-share-{width}")
   if kind=="after":check_share_geo(geom,width,5)
   if width==390:
    pdf=OUT/f"{kind}-share.pdf";pdf_download(page,pdf)
    if kind=="after":
     old=OUT/"before-share.pdf"
     assert subprocess.check_output(["pdftotext",str(old),"-"])==subprocess.check_output(["pdftotext",str(pdf),"-"])
     assert raster(old)==raster(pdf),"PDF rendered output changed"
     btn(page,"Copy link").click()
     page.wait_for_function("document.querySelector('dialog.share [role=status]')?.innerText.includes('Copied')")
     copied=page.evaluate("navigator.clipboard.readText()")
     assert re.match(r"http://127\.0\.0\.1:8793/#s[A-Za-z0-9_-]{22}$",copied),copied
     btn(page,"Share link").click()
     expect(page.locator("dialog.share")).to_be_visible()
     assert page.evaluate("window.__qaShare.url")==copied
     btn(page,"Copy text").click();page.wait_for_function("document.querySelector('dialog.share [role=status]')?.innerText.includes('Copied')")
     assert "QA Conduct and Share" in page.evaluate("navigator.clipboard.readText()")
     btn(page,"Share PDF").click()
     data=page.evaluate("window.__qaShare")
     assert data["files"][0]["type"]=="application/pdf" and data["files"][0]["size"]==pdf.stat().st_size,data
     recipient=context.new_page();recipient.goto(copied,wait_until="networkidle")
     if btn(recipient,"Got it").count():btn(recipient,"Got it").click()
     expect(recipient.locator("article.sharedPaper")).to_contain_text("QA Conduct and Share")
     capture(recipient,"after-share-recipient-390")
     recipient.close()
     RESULT["share-actual-functions"]={"copyLink":True,"encryptedLocalRecipient":True,"copyText":True,"pdfDownload":True,"nativeShareLinkFixture":True,"nativeSharePDFFixture":True,"renderedPDFIdentical":True}
   if kind=="after":RESULT[f"share-{width}"]=geom
   assert not errors+external,(kind,width,errors,external)
   context.close()
 # Verify browsers with only 3 available actions also fill available space.
 for width,height in [(390,844),(1366,900)]:
  c=browser.new_context(viewport={"width":width,"height":height},service_workers="block",accept_downloads=True)
  page,errors,external=editor(c,"/",False);open_share(page)
  g=share_geom(page);check_share_geo(g,width,3);capture(page,f"after-share-no-native-{width}")
  assert not errors+external; c.close()
 browser.close()
(OUT/"result.json").write_text(json.dumps(RESULT,indent=2))
print("Conduct tick, hourglass, reset, overtime, motion preference, dark/fullscreen, teleprompter and Share grid/functions/PDF parity passed for actual browser.")
