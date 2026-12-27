import json,re,subprocess,pathlib,time
from playwright.sync_api import sync_playwright, expect
out=pathlib.Path("evidence");out.mkdir(exist_ok=True)
ORIGIN="http://127.0.0.1:8769"
def safe_name(n):return re.sub(r"[^a-zA-Z0-9.-]+","-",n)
def run(engine,browser_name,width,height):
 browser=engine.launch()
 context=browser.new_context(viewport={"width":width,"height":height},accept_downloads=True)
 if browser_name=="chromium":context.grant_permissions(["clipboard-read","clipboard-write"])
 page=context.new_page();errors=[];external=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 unexpected_old_main=[]
 page.on("request",lambda request:unexpected_old_main.append(request.url) if "/assets/index-3JL4o8XR.js" in request.url else None)
 page.on("dialog",lambda d:d.accept() if any(m in d.message for m in ["Use this Bikol hymn","Replace hymn details","Restore automatic wording"]) else d.dismiss())
 def route(r):
  if r.request.url.startswith(ORIGIN):r.continue_()
  elif r.request.url.startswith("data:"):r.continue_()
  else:external.append(r.request.url);r.abort()
 page.route("**/*",route)
 prefix=f"{browser_name}-{width}"
 def snap(label,target=None):
  if target is not None:target.scroll_into_view_if_needed()
  page.screenshot(path=str(out/(prefix+"-"+safe_name(label)+".png")),full_page=False)
 def button(name):return page.get_by_role("button",name=name,exact=True).first
 def select_lang(value):
  selector=page.get_by_label("Program language",exact=True)
  expect(selector).to_be_visible();selector.select_option(str(value))
  expect(selector).to_have_value(str(value))
 def open_hymn(label):
  s=page.locator("summary").filter(has_text=re.compile(label,re.I)).first
  if s.count()==0:s=page.get_by_text(re.compile(label,re.I)).first
  s.scroll_into_view_if_needed();
  if not s.evaluate("el=>el.parentElement?.tagName==='DETAILS'&&el.parentElement.open"):s.click()
 def preview(mode):
  button("Preview & print").click()
  button(mode).click()
  expect(page.locator("article").first).to_be_visible()
  return page.locator("article").first
 def check_no_overflow():
  assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"page horizontally overflows"
 def select_bikol():
  b=button("Browse Bikol hymns")
  if b.count():b.click()
  field=page.get_by_role("searchbox",name="Search Bikol hymns by number or title",exact=True)
  expect(field).to_be_visible()
  expect(page.get_by_text("45 official entries",exact=False).and_(page.locator(":visible")).first).to_be_visible()
  field.fill("#16")
  candidate=page.get_by_role("button",name=re.compile(r"#16 An Paratubos Nagadan")).first
  expect(candidate).to_be_visible();snap("official-Bikol-16-search",candidate)
  candidate.click()
  expect(page.get_by_text("Selected output edition: Bikol (Bicolano)",exact=True).and_(page.locator(":visible")).first).to_be_visible()
  expect(page.get_by_role("link",name="Official selected hymn source")).to_have_attribute("href","https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/behold-the-great-redeemer-die?lang=bik")
  snap("selected-Bikol-16",page.get_by_role("link",name="Official selected hymn source"))
 page.goto(ORIGIN,wait_until="networkidle")
 if button("Got it").count():button("Got it").click()
 expect(button("Sacrament Meeting")).to_be_visible()
 button("Sacrament Meeting").click()
 select_lang(3)
 expect(page.get_by_text("Bikol program wording — draft, native-speaker review needed.",exact=False)).to_be_visible()
 page.get_by_label("Title",exact=True).fill("QA Bikol Review")
 attendance=page.locator('input[placeholder="Not recorded"]').first
 attendance.fill("10");snap("Bikol-program-language",page.get_by_label("Program language",exact=True))
 open_hymn("Sacrament hymn")
 select_bikol();check_no_overflow()
 p=preview("Agenda")
 expect(p).to_contain_text("Himno para sa Sacramento")
 expect(p).to_contain_text("#16")
 expect(p).to_contain_text("An Paratubos Nagadan")
 expect(p).to_contain_text("Bikol wording draft")
 snap("Bikol-agenda",p)
 button("Script").click()
 expect(p).to_contain_text("Ngunyan, magkantahon kita")
 expect(p).to_contain_text("An Paratubos Nagadan, numero 16")
 expect(p).to_contain_text("Bikol wording draft")
 expect(p).to_contain_text("Official hymn #16")
 assert "https://www.churchofjesuschrist.org/study/manual/hymns" not in p.inner_text(),"print preview must use compact source cue"
 assert "undefined" not in p.inner_text() and "{speaker}" not in p.inner_text()
 snap("Bikol-script",p)
 button("Handout").click();expect(p).to_contain_text("An Paratubos Nagadan");snap("Bikol-handout",p)
 button("Back").click()
 # Test the actual Bikol-language script PDF and copied output separately
 # from the English program/mixed-hymn rendering.
 if browser_name=="chromium":
  button("Share").click();button("Conductor’s script").click()
  button("Copy text").click()
  body=page.evaluate("navigator.clipboard.readText()")
  assert "Bikol wording draft" in body and "An Paratubos Nagadan, numero 16" in body,body
  (out/(prefix+"-Bikol-script-copied.txt")).write_text(body)
  expect(button("PDF")).to_be_enabled(timeout=20000)
  with page.expect_download(timeout=20000) as d:button("PDF").click()
  pdf=out/(prefix+"-Bikol-script.pdf");d.value.save_as(str(pdf))
  pdf_text=subprocess.check_output(["pdftotext",str(pdf),"-"],text=True)
  assert "An Paratubos Nagadan" in " ".join(pdf_text.split()) and "Bikol wording draft" in " ".join(pdf_text.split()),pdf_text
  (out/(prefix+"-Bikol-script.txt")).write_text(pdf_text)
  snap("Bikol-script-share")
  button("Close").click()
 select_lang(0)
 p=preview("Script");expect(p).to_contain_text("hymn number 16")
 expect(p).to_contain_text("An Paratubos Nagadan");snap("English-script-Bikol-hymn",p)
 button("Agenda").click();expect(p).to_contain_text("Bikol (Bicolano) · #16 · An Paratubos Nagadan")
 snap("English-agenda-Bikol-hymn",p)
 button("Back").click()
 button("Share").click()
 if browser_name=="chromium":
  hand=button("Handout")
  if hand.count():hand.click()
  button("Copy text").click()
  clipboard=page.evaluate("navigator.clipboard.readText()")
  assert "An Paratubos Nagadan" in clipboard and "#16" in clipboard,clipboard
  (out/(prefix+"-copied-hymn.txt")).write_text(clipboard)
  expect(button("PDF")).to_be_enabled(timeout=20000)
  snap("PDF-ready",button("PDF"))
  with page.expect_download(timeout=20000) as d:button("PDF").click()
  pdf=out/(prefix+"-mixed-Bikol-hymn.pdf");d.value.save_as(str(pdf))
  pdf_text=subprocess.check_output(["pdftotext",str(pdf),"-"],text=True)
  assert "An Paratubos Nagadan" in " ".join(pdf_text.split()) and "Attendance: 10" in " ".join(pdf_text.split()),pdf_text
  (out/(prefix+"-mixed-Bikol-hymn.txt")).write_text(pdf_text)
 button("Close").click()
 # Existing Tagalog and Cebuano output languages still generate actual PDF
 # with independent Bikol hymn identity. Do not change global UI language.
 if browser_name=="chromium":
  for language,word in [(1,"Dumalo"),(2,"Mitambong")]:
   select_lang(language);button("Share").click()
   expect(button("PDF")).to_be_enabled(timeout=20000)
   with page.expect_download(timeout=20000) as d:button("PDF").click()
   pdf=out/(prefix+f"-legacy-{language}-mixed-hymn.pdf");d.value.save_as(str(pdf))
   pdf_text=subprocess.check_output(["pdftotext",str(pdf),"-"],text=True)
   assert "An Paratubos Nagadan" in " ".join(pdf_text.split()) and word in " ".join(pdf_text.split()),pdf_text
   (out/(prefix+f"-legacy-{language}-mixed-hymn.txt")).write_text(pdf_text)
   button("Close").click()
 # Retain the selected Bikol identity when switching to the legacy English catalogue.
 select_lang(3);open_hymn("Sacrament hymn")
 button("English / Tagalog / Cebuano hymns").click()
 page.get_by_role("searchbox",name="Search hymns by number or title",exact=True).fill("1")
 legacy=page.get_by_role("button",name=re.compile(r"^#1 The Morning Breaks")).first
 expect(legacy).to_be_visible();legacy.click()
 p=preview("Script");expect(p).to_contain_text("The Morning Breaks")
 expect(p).to_contain_text("English hymn edition");snap("Bikol-program-English-hymn",p)
 button("Back").click();open_hymn("Sacrament hymn");button("Use selected Bikol hymn").click()
 p=preview("Agenda");expect(p).to_contain_text("An Paratubos Nagadan")
 # Reopen same stored data after refresh.
 button("Back").click();page.reload(wait_until="networkidle")
 if button("Got it").count():button("Got it").click()
 button("Programs").click()
 page.get_by_role("button",name=re.compile("QA Bikol Review")).first.click()
 expect(page.get_by_label("Program language",exact=True)).to_have_value("3")
 p=preview("Agenda");expect(p).to_contain_text("An Paratubos Nagadan");expect(p).to_contain_text("Attendance")
 snap("reopened-persisted-Bikol",p)
 check_no_overflow()
 assert not unexpected_old_main,("PDF unexpectedly loaded original main app",unexpected_old_main)
 assert not errors,errors
 assert not external,external
 (out/(prefix+"-result.json")).write_text(json.dumps({"pass":True,"browser":browser_name,"width":width,"height":height,"errors":errors,"externalRequests":external},indent=2))
 browser.close()

def migration(engine):
 import os,gzip,base64
 browser=engine.launch()
 context=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True)
 page=context.new_page();errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 page.goto(ORIGIN,wait_until="networkidle")
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 page.get_by_role("button",name="Sacrament Meeting",exact=True).first.click()
 page.get_by_label("Title",exact=True).fill("QA Existing English Record")
 page.locator('input[placeholder="Not recorded"]').first.fill("10")
 page.wait_for_timeout(300)
 page.get_by_role("button",name="Back",exact=True).first.click()
 page.get_by_role("button",name="Programs",exact=True).first.click()
 expect(page.get_by_role("button",name=re.compile("QA Existing English Record")).first).to_be_visible()
 # Exact accepted old PWA is running, and the record belongs only to this
 # synthetic local browser storage. Observe old cache/controller.
 page.wait_for_function("navigator.serviceWorker.controller !== null",timeout=30000)
 old=page.evaluate("caches.keys()");assert any(x.startswith("ward-") for x in old) and not any(x.startswith("ward-bikol-review-") for x in old),old
 print("OLD CACHE",old,flush=True)
 page.screenshot(path=str(out/"migration-old-record.png"))
 # Swap only the LOCAL test server's directory to the new review bundle.
 temporary=pathlib.Path("bikol-serve-new");temporary.symlink_to(pathlib.Path("bikol-output").resolve(),target_is_directory=True)
 os.replace(temporary,pathlib.Path("bikol-serve"))
 assert "ward-bikol-review-" in pathlib.Path("bikol-serve/sw.js").read_text()
 assert "ward-bikol-review-" in page.evaluate("fetch('/sw.js',{cache:'reload'}).then(r=>r.text())")
 page.evaluate("async()=>{const reg=await navigator.serviceWorker.getRegistration(); await reg.update()}")
 page.wait_for_function("caches.keys().then(a=>a.some(k=>k.startsWith('ward-bikol-review-')))",timeout=30000)
 page.wait_for_function("navigator.serviceWorker.getRegistration().then(async r=>!!r.waiting||!(await caches.keys()).some(k=>k.startsWith('ward-')&&!k.startsWith('ward-bikol-review-')))",timeout=30000)
 page.close()
 # Closing the old controlled tab lets the existing SW installation
 # lifecycle activate naturally; no force bypass or storage clearing.
 page=context.new_page();page.on("pageerror",lambda e:errors.append(str(e)));page.goto(ORIGIN,wait_until="networkidle")
 page.reload(wait_until="networkidle")
 page.wait_for_function("caches.keys().then(a=>a.some(k=>k.startsWith('ward-bikol-review-'))&&!a.some(k=>k.startsWith('ward-')&&!k.startsWith('ward-bikol-review-')))",timeout=30000)
 html=page.evaluate("async()=>{const name=(await caches.keys()).find(k=>k.startsWith('ward-bikol-review-'));const cache=await caches.open(name);return Promise.all([cache.match('/'),cache.match('/index.html')].map(async p=>(await p).text()))}")
 assert all("index-bikol-review-" in h for h in html),"review cache still contains old HTML"
 page.reload(wait_until="networkidle")
 # Confirm the active tab itself loaded the new main, not merely a newly
 # populated cache. Regular reloads only; never clear IndexedDB/cache manually.
 for attempt in range(3):
  scripts=page.evaluate("Array.from(document.scripts).map(s=>s.src)")
  print("ACTIVE TAB SCRIPTS",scripts,flush=True)
  if any("index-bikol-review-" in u for u in scripts):break
  page.reload(wait_until="networkidle")
 else:
  page.screenshot(path=str(out/"migration-stale-tab.png"))
  raise AssertionError("Returning tab failed to load current reviewed script despite updated cache")
 page.screenshot(path=str(out/"migration-new-dashboard.png"))
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 page.get_by_role("button",name="Programs",exact=True).first.click()
 expect(page.get_by_role("button",name=re.compile("QA Existing English Record")).first).to_be_visible()
 expect(page.get_by_text("Attendance: 10",exact=True).first).to_be_visible()
 page.screenshot(path=str(out/"migration-new-list.png"))
 card=page.locator(".entry").filter(has_text="QA Existing English Record").first
 expect(card).to_be_visible()
 card.get_by_role("button",name="Edit",exact=True).click()
 print("EDITOR STATE",page.locator("body").inner_text()[:1300],flush=True)
 page.screenshot(path=str(out/"migration-new-editor-observed.png"))
 expect(page.get_by_role("button",name="Preview & print",exact=True)).to_be_visible()
 expect(page.get_by_label("Program language",exact=True)).to_have_value("-1")
 page.screenshot(path=str(out/"migration-new-record.png"))
 # Reopen offline using actual newly installed service-worker caches.
 context.set_offline(True);page.reload(wait_until="load")
 assert any("index-bikol-review-" in u for u in page.evaluate("Array.from(document.scripts).map(s=>s.src)")),"offline navigation reverted to an old app"
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 page.get_by_role("button",name="Programs",exact=True).first.click()
 expect(page.get_by_role("button",name=re.compile("QA Existing English Record")).first).to_be_visible()
 expect(page.get_by_text("Attendance: 10",exact=True).first).to_be_visible()
 page.screenshot(path=str(out/"migration-offline-record.png"))
 context.set_offline(False)
 # Verify the revised local reader accepts the new program-language index;
 # this is a synthetic self-contained link, not an external service request.
 shared={"title":"QA Bikol Shared Output","meta":"Bikol wording draft · native-speaker review needed","script":True,"l":3,"rows":[["Himno para sa Sacramento","An Paratubos Nagadan, numero 16."]]}
 fragment=base64.urlsafe_b64encode(gzip.compress(json.dumps(shared).encode(),mtime=0)).decode().rstrip("=")
 page.goto(ORIGIN+"/#program-v1="+fragment,wait_until="networkidle")
 page.reload(wait_until="networkidle")
 expect(page.get_by_text("QA Bikol Shared Output",exact=True)).to_be_visible()
 expect(page.get_by_text("An Paratubos Nagadan, numero 16.",exact=True)).to_be_visible()
 page.screenshot(path=str(out/"local-Bikol-shared-reader.png"))
 assert not errors,errors
 (out/"migration-result.json").write_text(json.dumps({"pass":True,"oldCache":old,"newCache":page.evaluate("caches.keys()"),"recordRetained":True,"offline":True,"localBikolReader":True},indent=2))
 browser.close()

with sync_playwright() as p:
 import os
 if os.environ.get('SCENARIO')=='migration':migration(p.chromium)
 else:
  run(p.chromium,"chromium",390,844)
  run(p.webkit,"webkit",1024,768)
