import json,pathlib,gzip,base64,hashlib,subprocess,re
from playwright.sync_api import sync_playwright,expect
OUT=pathlib.Path("reader-evidence");OUT.mkdir(exist_ok=True)
ORIGIN="http://127.0.0.1:8792"
fixtures={
 "handout":{"title":"QA Sacrament Meeting","meta":"Sunday, December 27 · 09:00 · Attendance: 10","script":False,"l":0,"paperStyle":{"frame":0,"mark":0},"rows":[["Opening hymn","Selected hymn"],["Opening prayer","QA participant"],["Announcements","Synthetic reminder"],["Sacrament hymn","Selected hymn"],["Speaker","QA speaker"],["Closing prayer","QA participant"]]},
 "agenda":{"title":"QA Ward Activity Agenda","meta":"Saturday · 15:00 · Community room","script":False,"l":0,"paperStyle":{"frame":3,"mark":1},"rows":[["Welcome","Coordinator"],["Activity","Short group exercise"],["Closing","Coordinator"]]},
 "script":{"title":"QA Conducting Script","meta":"Bikol wording draft · review only","script":True,"l":3,"paperStyle":{"frame":0,"mark":0},"rows":[["Opening","Welcome to the synthetic meeting."],["Announcements","Please check the schedule."],["Closing","Thank you for attending."]]}
}
def fragment(doc):return "#program-v1="+base64.urlsafe_b64encode(gzip.compress(json.dumps(doc).encode(),mtime=0)).decode().rstrip("=")
def measure(page):
 return page.evaluate("""()=>{
 const m=document.querySelector('#root > main.wrap.preview'),a=m.querySelector('article.sharedPaper'),h=m.querySelector('.bar.heading.controls'),s=h.querySelector(':scope > span'),b=h.querySelector(':scope > button');
 const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right}};
 return {viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,main:box(m),article:box(a),heading:box(h),title:box(s),print:box(b),text:a.innerText,ornaments:Array.from(a.querySelectorAll('.folio img')).map(x=>({src:x.getAttribute('src'),loaded:x.complete&&x.naturalWidth>0})),printAction:b.textContent.trim()}
 }""")
def open_reader(context,url,doc):
 page=context.new_page();errs=[];external=[];posts=[]
 page.on("pageerror",lambda e:errs.append(str(e)))
 page.on("request",lambda q:(posts.append(q.url) if q.method!="GET" else None))
 def route(r):
  if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:"):r.continue_()
  else:external.append(r.request.url);r.abort()
 page.route("**/*",route)
 page.goto(url+fragment(doc),wait_until="networkidle")
 got=page.get_by_role("button",name="Got it",exact=True)
 if got.count():got.click()
 expect(page.locator("article.sharedPaper")).to_be_visible()
 expect(page.locator("article.sharedPaper")).to_contain_text(doc["title"])
 page.evaluate("async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images).map(i=>i.decode().catch(()=>{})))}")
 return page,errs,external,posts
def image_hashes(pdf):
 prefix=pdf.with_suffix("")
 subprocess.run(["pdftoppm","-r","110","-png",str(pdf),str(prefix)],check=True)
 return [hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(prefix.parent.glob(prefix.name+"-*.png"))]
def compare_print(page_before,page_after,case):
 for page,kind in [(page_before,"before"),(page_after,"after")]:
  page.evaluate("window.print=()=>{window.__qaPrintPressed=true}")
  page.locator("main.wrap.preview > .bar.heading.controls > button.primary").click()
  assert page.evaluate("window.__qaPrintPressed===true"),"Print control was not wired"
  page.pdf(path=str(OUT/f"print-{case}-{kind}.pdf"),format="A4",print_background=True,prefer_css_page_size=True)
 before=OUT/f"print-{case}-before.pdf";after=OUT/f"print-{case}-after.pdf"
 text1=subprocess.check_output(["pdftotext",str(before),"-"]);text2=subprocess.check_output(["pdftotext",str(after),"-"])
 assert text1==text2 and fixtures[case]["title"].encode() in text1
 a,b=image_hashes(before),image_hashes(after)
 assert a and a==b,(case,"printed pages changed",a,b)
 return {"pages":len(a),"rasterSha256":a,"textIdentical":True}
results={};pdfs={}
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:
  for case,doc in fixtures.items():
   c1=browser.new_context(viewport={"width":width,"height":height},service_workers="block")
   c2=browser.new_context(viewport={"width":width,"height":height},service_workers="block")
   before,be,bx,bp=open_reader(c1,ORIGIN+"/__before",doc)
   after,ae,ax,ap=open_reader(c2,ORIGIN,doc)
   old=measure(before);new=measure(after)
   assert old["text"]==new["text"] and old["ornaments"]==new["ornaments"],(case,"content or ornament changed")
   assert all(x["loaded"] for x in new["ornaments"])
   assert new["scrollWidth"]<=width+2,(width,case,new)
   if width<=800:
    assert 13.5<=new["main"]["x"]<=14.5,(width,case,new)
    assert 13.5<=width-new["main"]["right"]<=14.5,(width,case,new)
    assert abs(new["article"]["x"]-new["main"]["x"])<=1 and abs(new["article"]["right"]-new["main"]["right"])<=1
    assert abs(new["title"]["x"]-new["article"]["x"])<=1 and abs(new["print"]["right"]-new["article"]["right"])<=1
    assert new["print"]["h"]>=44 and new["title"]["right"]<=new["print"]["x"]+1
   else:
    assert all(old[k]==new[k] for k in ["main","article","heading","title","print"]),("desktop changed",case)
   before.screenshot(path=str(OUT/f"{case}-{width}-before.png"),full_page=True)
   after.screenshot(path=str(OUT/f"{case}-{width}-after.png"),full_page=True)
   if width==390:pdfs[case]=compare_print(before,after,case)
   assert not(be+ae+bx+ax+bp+ap),(be,ae,bx,ax,bp,ap)
   results[f"{case}-{width}"]={"before":old,"after":new};print(case,width,"before/after main",old["main"],new["main"],flush=True)
   c1.close();c2.close()
 # Non-reader dashboard: fix must not match its DOM or affect footer geometry.
 for width in [390,1366]:
  vals=[]
  for route in ["/__before","/"]:
   context=browser.new_context(viewport={"width":width,"height":900},service_workers="block")
   page=context.new_page();page.goto(ORIGIN+route,wait_until="networkidle")
   if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
   expect(page.locator("#android-download a.apk-download")).to_have_attribute("href",re.compile("v0.2.5-rn-preview.1"))
   assert page.locator("#root > main.wrap.preview:has(> article.sharedPaper)").count()==0
   vals.append(page.evaluate("""()=>{let a=document.querySelector('#android-download a.apk-download').getBoundingClientRect();return [a.x,a.width,a.height]}"""))
   context.close()
  assert vals[0]==vals[1],("dashboard footer changed",width,vals)
 browser.close()
(OUT/"result.json").write_text(json.dumps({"screen":results,"print":pdfs,"dashboardUnchanged":True},indent=2))
print("12 shared reader responsive comparisons and 3 exact rendered PDF comparisons passed. No API POSTs or external requests; dashboard unchanged.")
