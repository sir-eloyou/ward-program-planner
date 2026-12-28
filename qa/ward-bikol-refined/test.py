import json,re,subprocess,pathlib,time
from playwright.sync_api import sync_playwright, expect
out=pathlib.Path("evidence");out.mkdir(exist_ok=True)
ORIGIN="http://127.0.0.1:8769"

def route_button(page,name):
 button=page.get_by_role("button",name=name,exact=True).first
 if button.count() and button.is_visible():return button
 trigger=page.locator(".ward-mobile-nav-toggle")
 if trigger.count() and trigger.is_visible():
  if trigger.get_attribute("aria-expanded")!="true":trigger.click()
  return page.get_by_role("menuitem",name=name,exact=True).first
 return button

def safe_name(n):return re.sub(r"[^a-zA-Z0-9.-]+","-",n)
def run(engine,browser_name,width,height):
 browser=engine.launch()
 context=browser.new_context(viewport={"width":width,"height":height},accept_downloads=True)
 if browser_name=="chromium":context.grant_permissions(["clipboard-read","clipboard-write"])
 page=context.new_page();errors=[];external=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 unexpected_old_main=[]
 page.on("request",lambda request:unexpected_old_main.append(request.url) if any(old in request.url for old in ("/assets/index-3JL4o8XR.js","/assets/index-conduct-review-5bd64115a652.js","/assets/index-bikol-review-323e30082744.js")) else None)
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
 page.goto(ORIGIN,wait_until="domcontentloaded");expect(button("Sacrament Meeting")).to_be_visible(timeout=25000)
 if button("Got it").count():button("Got it").click()
 expect(button("Sacrament Meeting")).to_be_visible()
 button("Sacrament Meeting").click()
 select_lang(3)
 expect(page.locator(".fieldHelp").filter(has_text="Draft na pagsalin sa Bikol, dai opisyal.").first).to_be_visible()
 page.get_by_label("Title",exact=True).fill("QA Bikol Review")
 page.get_by_label("Date",exact=True).fill("2026-12-27")
 page.get_by_label("Presiding",exact=True).fill("QA Presider")
 attendance=page.locator('input[placeholder="Not recorded"]').first
 attendance.fill("10");snap("Bikol-program-language",page.get_by_label("Program language",exact=True))
 open_hymn("Sacrament hymn")
 select_bikol();check_no_overflow()
 p=preview("Agenda")
 expect(p).to_contain_text("Himno para sa Sakramento")
 expect(p).to_contain_text("#16")
 expect(p).to_contain_text("An Paratubos Nagadan")
 expect(p).to_contain_text("Draft na pagsalin sa Bikol")
 expect(p).to_contain_text("Bilang kan nagtambong: 10");expect(p).to_contain_text("Domingo, 27 Disyembre 2026")
 assert "(English)" not in p.inner_text(),p.inner_text()
 snap("Bikol-agenda",p)
 button("Script").click()
 expect(p).to_contain_text("Ngunyan, magkantahon kita")
 expect(p).to_contain_text("An Paratubos Nagadan, numero 16")
 expect(p).to_contain_text("Draft na pagsalin sa Bikol")
 expect(p).to_contain_text("Opisyal na himno #16")
 assert "https://www.churchofjesuschrist.org/study/manual/hymns" not in p.inner_text(),"print preview must use compact source cue"
 assert "undefined" not in p.inner_text() and "{speaker}" not in p.inner_text()
 assert "Administration of the sacrament (English fallback)" not in p.inner_text()
 expect(p).to_contain_text("QA Presider");expect(p).to_contain_text("Sakramento")
 snap("Bikol-script",p)
 button("Handout").click();expect(p).to_contain_text("An Paratubos Nagadan");assert "(English)" not in p.inner_text();snap("Bikol-handout",p)
 button("Back").click()
 # Test the actual Bikol-language script PDF and copied output separately
 # from the English program/mixed-hymn rendering.
 if browser_name=="chromium":
  button("Share").click();button("Conductor’s script").click()
  button("Copy text").click()
  body=page.evaluate("navigator.clipboard.readText()")
  assert "Draft na pagsalin sa Bikol" in body and "An Paratubos Nagadan, numero 16" in body,body
  (out/(prefix+"-Bikol-script-copied.txt")).write_text(body)
  expect(button("PDF")).to_be_enabled(timeout=20000)
  with page.expect_download(timeout=20000) as d:button("PDF").click()
  pdf=out/(prefix+"-Bikol-script.pdf");d.value.save_as(str(pdf))
  pdf_text=subprocess.check_output(["pdftotext",str(pdf),"-"],text=True)
  assert "An Paratubos Nagadan" in " ".join(pdf_text.split()) and "Draft na pagsalin sa Bikol" in " ".join(pdf_text.split()) and "Sakramento" in pdf_text,pdf_text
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
 expect(p).to_contain_text("Edisyon na English");snap("Bikol-program-English-hymn",p)
 button("Back").click();open_hymn("Sacrament hymn");button("Use selected Bikol hymn").click()
 p=preview("Agenda");expect(p).to_contain_text("An Paratubos Nagadan")
 # Reopen same stored data after refresh.
 button("Back").click();page.reload(wait_until="domcontentloaded");expect(page.locator("header .brand")).to_be_visible(timeout=25000)
 if button("Got it").count():button("Got it").click()
 route_button(page,"Programs").click()
 # Past fixed-date fixture can fall before current CI date.
 if page.get_by_role("button",name=re.compile("QA Bikol Review")).count()==0:button("Past").click()
 page.get_by_role("button",name=re.compile("QA Bikol Review")).first.click()
 expect(page.get_by_label("Program language",exact=True)).to_have_value("3")
 p=preview("Agenda");expect(p).to_contain_text("An Paratubos Nagadan");expect(p).to_contain_text("Bilang kan nagtambong")
 snap("reopened-persisted-Bikol",p)
 check_no_overflow()
 assert not unexpected_old_main,("PDF unexpectedly loaded original main app",unexpected_old_main)
 assert not errors,errors
 assert not external,external
 (out/(prefix+"-result.json")).write_text(json.dumps({"pass":True,"browser":browser_name,"width":width,"height":height,"errors":errors,"externalRequests":external},indent=2))
 browser.close()

def interface(engine):
 browser=engine.launch()
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="block")
 page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
 page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:") or r.request.url.startswith("blob:") else r.abort())
 page.goto(ORIGIN,wait_until="domcontentloaded")
 expect(page.get_by_role("button",name="Sacrament Meeting",exact=True)).to_be_visible()
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 page.get_by_role("button",name="Language — English",exact=True).click()
 page.get_by_role("menuitemradio",name="Bikol (Bicolano)",exact=True).click()
 expect(page.locator("header .brand")).to_be_visible()
 expect(page.get_by_role("button",name="Pagtipon para sa Sakramento",exact=True)).to_be_visible()
 page.screenshot(path=str(out/"Bikol-interface-dashboard.png"))
 page.get_by_role("button",name="Pagtipon para sa Sakramento",exact=True).click()
 expect(page.get_by_label("Wika kan programa",exact=True)).to_be_visible()
 expect(page.get_by_label("Titulo",exact=True)).to_be_visible()
 page.get_by_label("Titulo",exact=True).fill("QA Bikol Interface")
 page.get_by_label("Wika kan programa",exact=True).select_option("3")
 expect(page.locator(".fieldHelp").filter(has_text="Draft na pagsalin sa Bikol, dai opisyal.").first).to_be_visible()
 page.screenshot(path=str(out/"Bikol-interface-editor.png"))
 assert not errors,errors
 c.close();browser.close()

def locale_precedence(engine):
 browser=engine.launch()
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:
  c=browser.new_context(viewport={"width":width,"height":height},service_workers="block")
  c.grant_permissions(["clipboard-read","clipboard-write"])
  page=c.new_page();errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:") or r.request.url.startswith("blob:") else r.abort())
  def b(name):return page.get_by_role("button",name=name,exact=True).first
  def photo(name):page.screenshot(path=str(out/f"locale-{width}-{name}.png"))
  def menu(index):
   page.locator(".languageToggle").click()
   page.get_by_role("menuitemradio").nth(index).click()
  def back():page.get_by_role("button",name=re.compile(r"^(Back|Bumalik)")).first.click()
  page.goto(ORIGIN+"/__baseline",wait_until="domcontentloaded")
  expect(b("Sacrament Meeting")).to_be_visible(timeout=30000)
  if b("Got it").count():b("Got it").click()
  b("Sacrament Meeting").click()
  page.get_by_label("Title",exact=True).fill("QA Before Bikol Upgrade")
  page.get_by_label("Presiding",exact=True).fill("QA Original Presider")
  b("Back").click()
  menu(3)
  # Existing deployed bug: global UI locale is Bikol, but inherited program
  # output is still English. Preserve actual persisted synthetic program.
  page.get_by_role("button",name=re.compile("QA Before Bikol Upgrade")).first.click()
  page.get_by_role("button",name=re.compile(r"^Preview & print")).first.click()
  expect(page.locator("article").first).to_be_visible()
  expect(page.locator("article").first).to_have_attribute("lang","en")
  photo("before-English-output")
  # Load exact new HTML with same IndexedDB and globe preference.
  page.goto(ORIGIN,wait_until="domcontentloaded")
  expect(page.locator("header .brand")).to_be_visible(timeout=30000)
  page.get_by_role("button",name=re.compile("QA Before Bikol Upgrade")).first.click()
  expect(page.get_by_label("Wika kan programa",exact=True)).to_have_value("-1")
  expect(page.get_by_label("Titulo",exact=True)).to_have_value("QA Before Bikol Upgrade")
  b("Hilingon asin i-print").click()
  p=page.locator("article").first
  expect(p).to_contain_text("Draft na pagsalin sa Bikol")
  expect(p).to_contain_text("QA Before Bikol Upgrade")
  expect(p).to_have_attribute("lang","bik")
  b("Iskrip").click()
  expect(p).to_contain_text("Pag-abiabi")
  photo("after-inherited-script")
  b("Agenda").click();expect(p).to_contain_text("Himno sa pagbukas");photo("after-inherited-agenda")
  b("Handout").click();expect(p).to_contain_text("Himno sa pagbukas");photo("after-inherited-handout")
  back()
  b("Panginutan an pagtipon").click()
  timer=page.locator(".conductTimer")
  expect(timer).to_be_visible();expect(timer).to_contain_text("Natadang oras")
  initial=timer.locator(".conductCountdown").inner_text()
  page.wait_for_timeout(1200)
  assert timer.locator(".conductCountdown").inner_text()!=initial
  b("Ibalik sa umpisa").click()
  photo("after-inherited-conduct")
  b("Teleprompter").click();expect(page.locator(".prompter")).to_be_visible()
  photo("after-inherited-teleprompter")
  # Return by a fresh navigation; no program data changed.
  page.goto(ORIGIN,wait_until="domcontentloaded")
  expect(page.locator("header .brand")).to_be_visible()
  b("Pagtipon para sa Sakramento").click()
  expect(page.get_by_label("Wika kan programa",exact=True)).to_have_value("-1")
  page.get_by_label("Titulo",exact=True).fill("QA New Inherited Bikol")
  b("Hilingon asin i-print").click()
  expect(page.locator("article").first).to_contain_text("Draft na pagsalin sa Bikol")
  back()
  # Explicit English wins; a globe toggle alone does not mutate it.
  page.get_by_label("Wika kan programa",exact=True).select_option("0")
  b("Hilingon asin i-print").click()
  expect(page.locator("article").first).not_to_contain_text("Draft na pagsalin sa Bikol")
  back()
  menu(0);menu(3)
  expect(page.get_by_label("Wika kan programa",exact=True)).to_have_value("0")
  page.get_by_label("Wika kan programa",exact=True).select_option("-1")
  b("Hilingon asin i-print").click()
  expect(page.locator("article").first).to_contain_text("Draft na pagsalin sa Bikol")
  back()
  # Global Settings selectors include Bikol and persist explicit English.
  route_button(page,"Mga setting").click()
  expect(page.locator(".panel.settings select").nth(0)).to_have_value("3")
  expect(page.locator(".panel.settings select").nth(1)).to_have_value("3")
  page.locator(".panel.settings select").nth(1).select_option("0")
  page.locator(".panel.settings select").nth(2).select_option("0")
  # P() uses async Dexie writes; wait for committed actual record before
  # verifying reload persistence, rather than race an immediate navigation.
  page.wait_for_function("""()=>new Promise(resolve=>{const req=indexedDB.open("ward-planner");req.onerror=()=>resolve(false);req.onsuccess=()=>{const db=req.result;const tx=db.transaction("state","readonly");const get=tx.objectStore("state").get(1);get.onerror=()=>resolve(false);get.onsuccess=()=>{const a=get.result;resolve(a?.read===0&&a?.print===0&&a?.outputLanguageExplicit?.read===true&&a?.outputLanguageExplicit?.print===true)};tx.oncomplete=()=>db.close()}})""",timeout=20000)
  page.reload(wait_until="domcontentloaded")
  expect(page.locator("header .brand")).to_be_visible()
  route_button(page,"Mga setting").click()
  expect(page.locator(".panel.settings select").nth(1)).to_have_value("0")
  expect(page.locator(".panel.settings select").nth(2)).to_have_value("0")
  photo("after-explicit-global-preference")
  assert not errors,errors
  c.close()
 browser.close()


def review_toolbar(engine):
 browser=engine.launch()
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:
  c=browser.new_context(viewport={"width":width,"height":height},service_workers="block",accept_downloads=True)
  c.grant_permissions(["clipboard-read","clipboard-write"])
  page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:") or r.request.url.startswith("blob:") else r.abort())
  def b(n):return page.get_by_role("button",name=n,exact=True).first
  def photo(name):page.screenshot(path=str(out/f"toolbar-{width}-{name}.png"),full_page=False)
  def assert_no_overflow():
   assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
  page.goto(ORIGIN+"/__design_before",wait_until="domcontentloaded")
  expect(b("Sacrament Meeting")).to_be_visible(timeout=30000)
  if b("Got it").count():b("Got it").click()
  b("Sacrament Meeting").click()
  page.get_by_label("Title",exact=True).fill("QA Preview Design A")
  page.get_by_label("Program language",exact=True).select_option("0")
  page.get_by_label("Presiding",exact=True).fill("QA Presider")
  b("Preview & print").click()
  expect(page.locator("article").first).to_be_visible()
  expect(page.locator(".paper-options")).to_be_visible();photo("before-handout")
  page.goto(ORIGIN,wait_until="domcontentloaded")
  expect(page.locator("header .brand")).to_be_visible()
  page.get_by_role("button",name=re.compile("QA Preview Design A")).first.click()
  b("Preview & print").click()
  card=page.locator(".preview-control-card")
  expect(card).to_be_visible()
  expect(card.get_by_role("button",name="Handout",exact=True)).to_have_attribute("aria-pressed","true")
  toolbar=card.locator(".preview-toolbar")
  cells=toolbar.locator(":scope > *")
  assert cells.count()==6
  boxes=[cells.nth(i).bounding_box() for i in range(6)]
  assert all(x and x["height"]>=44 and x["width"]>50 for x in boxes),boxes
  if width<680:
   assert max(abs(boxes[i]["y"]-boxes[0]["y"]) for i in range(3))<2
   assert max(abs(boxes[i]["y"]-boxes[3]["y"]) for i in range(3,6))<2
   assert boxes[3]["y"]>boxes[0]["y"]
   assert max(x["width"] for x in boxes)-min(x["width"] for x in boxes)<2
  elif width<1050:
   assert max(x["y"] for x in boxes)-min(x["y"] for x in boxes)<2,boxes
  else:
   panel=card.bounding_box();paper=page.locator(".preview-layout>article").bounding_box()
   assert abs(panel["y"]-paper["y"])<2 and paper["x"]>panel["x"]+panel["width"],(panel,paper)
   assert boxes[0]["width"]>boxes[1]["width"]*1.9 and boxes[5]["width"]>boxes[4]["width"]*1.9
  assert_no_overflow();photo("after-handout")
  expect(card.get_by_role("combobox",name="Language")).to_have_value("0")
  expect(card.get_by_role("combobox",name="Paper size")).to_have_value("A4")
  card.get_by_role("combobox",name="Paper size").select_option("Letter")
  card.get_by_role("checkbox",name="Half page").check()
  expect(page.locator(".preview-layout>article")).to_have_class("half")
  card.get_by_role("button",name="Design",exact=True).click()
  design=page.locator("#preview-design-options")
  expect(design).to_be_visible()
  options=design.locator("fieldset").first.get_by_role("button")
  options.nth(1).click();expect(options.nth(1)).to_have_attribute("aria-pressed","true")
  photo("after-design-expanded");assert_no_overflow()
  for mode in ["Script","Agenda"]:
   card.get_by_role("button",name=mode,exact=True).click()
   expect(card.get_by_role("combobox",name="Paper size")).to_have_count(0)
   expect(card.get_by_role("checkbox",name="Half page")).to_have_count(0)
   expect(card.get_by_role("button",name="Design",exact=True)).to_have_count(0)
   expect(design).to_have_count(0)
   expect(page.locator(".preview-layout>article")).not_to_have_class("half")
   expect(card.get_by_role("button",name="Share",exact=True)).to_be_visible()
   expect(card.get_by_role("button",name="Print / PDF",exact=True)).to_be_visible()
   assert_no_overflow();photo("after-"+mode)
  card.get_by_role("button",name="Handout",exact=True).click()
  expect(card.get_by_role("combobox",name="Paper size")).to_have_value("Letter")
  expect(card.get_by_role("checkbox",name="Half page")).to_be_checked()
  expect(options.nth(1)).to_have_attribute("aria-pressed","true")
  card.get_by_role("button",name="Design",exact=True).click()
  card.get_by_role("checkbox",name="Half page").uncheck()
  card.get_by_role("combobox",name="Paper size").select_option("A4")
  page.evaluate("window.print=()=>window.__qaPrintCalled=true")
  card.get_by_role("button",name="Print / PDF",exact=True).click()
  assert page.evaluate("window.__qaPrintCalled===true")
  page.emulate_media(media="print")
  assert card.is_hidden()
  pdf=out/f"toolbar-{width}-actual-print.pdf"
  page.pdf(path=str(pdf),format="A4",prefer_css_page_size=True)
  text=subprocess.check_output(["pdftotext",str(pdf),"-"],text=True)
  assert "QA Preview Design A" in " ".join(text.split()) and "Preview controls" not in text,text
  page.emulate_media(media="screen")
  card.get_by_role("button",name="Share",exact=True).click()
  expect(page.locator("dialog.share")).to_be_visible()
  expect(b("PDF")).to_be_enabled(timeout=20000)
  with page.expect_download(timeout=20000) as dl:b("PDF").click()
  sharepdf=out/f"toolbar-{width}-actual-share.pdf";dl.value.save_as(str(sharepdf))
  assert "QA Preview Design A" in " ".join(subprocess.check_output(["pdftotext",str(sharepdf),"-"],text=True).split())
  b("Close").click()
  # Language controls invoke the original program language and immediately
  # switch actual handout content to the vetted Bikol locale.
  card.get_by_role("combobox",name="Language").select_option("3")
  expect(page.locator("article").first).to_have_attribute("lang","bik")
  expect(page.locator("article").first).to_contain_text("Draft na pagsalin sa Bikol")
  photo("after-handout-Bikol");assert_no_overflow()
  assert not errors,errors
  (out/f"toolbar-{width}-result.json").write_text(json.dumps({"pass":True,"cells":boxes,"paper_controls_hidden_in_other_modes":True,"print_and_share_pdf":True},indent=2))
  c.close()
 browser.close()


def attendance_design(engine):
 browser=engine.launch()
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:
  c=browser.new_context(viewport={"width":width,"height":height},service_workers="block")
  page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:") or r.request.url.startswith("blob:") else r.abort())
  def b(n):return page.get_by_role("button",name=n,exact=True).first
  def photo(name):page.screenshot(path=str(out/f"attendance-{width}-{name}.png"),full_page=False)
  def menu(index):
   page.locator(".languageToggle").click()
   page.get_by_role("menuitemradio").nth(index).click()
  def find(name):return page.get_by_role("button",name=re.compile(name)).first
  def snapshot(total,count,denom,name):
   card=page.locator(".attendance-highlight")
   expect(card).to_be_visible()
   expect(card.locator("[data-attendance-total]")).to_have_text(str(total))
   bar=card.get_by_role("progressbar")
   expect(bar).to_have_attribute("aria-valuenow",str(count))
   expect(bar).to_have_attribute("aria-valuemax",str(denom))
   expect(card.locator("[data-attendance-recorded]")).to_contain_text(str(count))
   assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
   a=card.locator(".attendance-total-tile").bounding_box();r=card.locator(".attendance-recorded-tile").bounding_box()
   if width<680:assert r["y"]>=a["y"]+a["height"],(a,r)
   else:assert abs(r["y"]-a["y"])<2 and r["x"]>=a["x"]+a["width"],(a,r)
   assert card.locator("[data-attendance-total]").evaluate("el=>getComputedStyle(el).backgroundColor==='rgba(0, 0, 0, 0)'&&getComputedStyle(el).color==='rgb(255, 255, 255)'")
   assert card.locator("[data-attendance-recorded]").evaluate("el=>getComputedStyle(el).backgroundColor==='rgba(0, 0, 0, 0)'")
   card.evaluate("el=>el.scrollIntoView({block:'center'})");photo(name)
  page.goto(ORIGIN+"/__attendance_before",wait_until="domcontentloaded")
  expect(b("Sacrament Meeting")).to_be_visible(timeout=30000)
  if b("Got it").count():b("Got it").click()
  # The app creates one default demo entry in a brand-new disposable browser
  # database. Clear only that seeded fixture through UI before 0-of-1 checks.
  page.on("dialog",lambda d:d.accept())
  while page.locator(".entry").count():
   before=page.locator(".entry").count()
   page.locator(".entry").first.get_by_role("button",name="Menu").click()
   b("Delete").click()
   expect(page.locator(".entry")).to_have_count(before-1)
  b("Sacrament Meeting").click();page.get_by_label("Title",exact=True).fill("QA Attendance Blank")
  page.get_by_label("Date",exact=True).fill("2030-01-06")
  expect(page.locator(".attendance-field input")).to_have_value("")
  b("Back").click()
  expect(page.locator(".attendance-overview")).to_contain_text("0/1")
  page.locator(".attendance-overview").scroll_into_view_if_needed();photo("before-blank")
  page.goto(ORIGIN,wait_until="domcontentloaded");expect(page.locator("header .brand")).to_be_visible()
  snapshot(0,0,1,"after-blank")
  expect(page.locator(".attendance-recorded-note")).to_have_text("No programs recorded yet")
  find("QA Attendance Blank").click()
  page.locator(".attendance-field input").fill("0")
  b("Back").click();snapshot(0,1,1,"after-recorded-zero")
  expect(page.locator(".attendance-recorded-note")).to_have_text("All programs recorded")
  find("QA Attendance Blank").click()
  page.locator(".attendance-field input").fill("12")
  b("Back").click();snapshot(12,1,1,"after-nonzero")
  b("Ward Activity").click();page.get_by_label("Title",exact=True).fill("QA Second Count")
  page.locator(".attendance-field input").fill("5")
  b("Back").click();snapshot(17,2,2,"after-total-two")
  find("QA Second Count").click()
  page.get_by_label("Date",exact=True).fill("2020-01-01")
  b("Back").click();snapshot(12,1,1,"after-upcoming-filter")
  b("Past").click();snapshot(5,1,1,"after-past-filter")
  row=page.locator(".entry").filter(has_text="QA Second Count").first
  row.get_by_role("button",name="Menu").click()
  b("Archive").click()
  b("Archived").click();snapshot(5,1,1,"after-archive-filter")
  b("Upcoming").click();snapshot(12,1,1,"after-upcoming-again")
  # Global locale selection changes labels, not the observed totals.
  menu(1);snapshot(12,1,1,"after-Tagalog")
  menu(2);snapshot(12,1,1,"after-Cebuano")
  menu(3);snapshot(12,1,1,"after-Bikol")
  expect(page.locator(".attendance-heading")).to_contain_text("Kabuuan kan pagtambong")
  expect(page.locator(".attendance-recorded-note")).to_have_text("Narehistro na an gabos na programa")
  entry=page.locator(".entry").filter(has_text="QA Attendance Blank").first
  expect(entry.locator(".day")).to_contain_text("Ene")
  expect(entry).to_contain_text("Domingo")
  assert entry.locator(".buttons button").evaluate_all("""buttons=>buttons.every(button=>{const b=button.getBoundingClientRect(),r=document.createRange();r.selectNodeContents(button);return Array.from(r.getClientRects()).every(x=>x.width===0||(x.left>=b.left-2&&x.right<=b.right+2&&x.top>=b.top-2&&x.bottom<=b.bottom+2))})"""),entry.inner_text()
  page.reload(wait_until="domcontentloaded")
  expect(page.locator("header .brand")).to_be_visible();snapshot(12,1,1,"after-reload")
  assert not errors,errors
  (out/f"attendance-{width}-result.json").write_text(json.dumps({"pass":True,"blank":0,"recordedZero":0,"recordedNonzero":12,"twoTotal":17,"past":5,"archived":5,"upcoming":12,"allLocales":True},indent=2))
  c.close()
 browser.close()



def dismiss_advisory(page):
 if page.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!="accepted":
  got=page.locator(".planner-advisory").get_by_role("button",name="Got it",exact=True)
  expect(got).to_be_visible(timeout=20000);got.click()
  expect(page.locator(".planner-advisory")).to_have_count(0)

def mobile_header(engine,browser_name,width,height):
 browser=engine.launch()
 c=browser.new_context(viewport={"width":width,"height":height},service_workers="block",accept_downloads=True)
 page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
 page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith("data:") or r.request.url.startswith("blob:") else r.abort())
 def b(n):return page.get_by_role("button",name=n,exact=True).first
 def photo(name):page.screenshot(path=str(out/f"nav-{browser_name}-{width}-{name}.png"),full_page=False)
 def menu_open():
  trigger.click();expect(trigger).to_have_attribute("aria-expanded","true")
  expect(panel).to_be_visible()
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
  box=panel.bounding_box();assert box["x"]>=0 and box["x"]+box["width"]<=width+1,box
 def choose(index):
  panel.get_by_role("menuitem").nth(index).click()
  expect(trigger).to_have_attribute("aria-expanded","false")
  expect(panel).to_have_count(0)
 def globe(index):
  page.locator(".languageToggle").click()
  page.get_by_role("menuitemradio").nth(index).click()
 def header_bounds():
  return page.locator("header").bounding_box(),page.locator("header .brand").bounding_box(),page.locator("header nav").bounding_box(),page.locator("header .languageToggle").bounding_box(),page.locator("header .desktop-ward-settings").bounding_box()
 page.goto(ORIGIN+"/__nav_before",wait_until="domcontentloaded")
 expect(b("Sacrament Meeting")).to_be_visible(timeout=30000)
 dismiss_advisory(page)
 old_header=page.locator("header").bounding_box();photo("before")
 if width>=768:
  old_header_layout=[page.locator(sel).bounding_box() for sel in ["header","header .brand","header nav","header .languageToggle"]]
 page.goto(ORIGIN,wait_until="domcontentloaded")
 expect(b("Sacrament Meeting")).to_be_visible(timeout=30000)
 dismiss_advisory(page)
 trigger=page.locator(".ward-mobile-nav-toggle");panel=page.locator(".ward-mobile-nav-panel")
 if width<768:
  expect(trigger).to_be_visible();expect(page.locator("header .desktop-ward-nav")).to_be_hidden()
  expect(page.locator(".desktop-ward-settings")).to_be_hidden()
  expect(page.locator(".languageToggle span")).to_be_hidden()
  expect(page.locator(".languageToggle svg").first).to_be_visible()
  expect(page.locator(".languageToggle")).to_have_attribute("aria-label",re.compile("English"))
  assert trigger.bounding_box()["width"]>=44 and page.locator(".languageToggle").bounding_box()["width"]>=44
  assert page.locator("header").bounding_box()["height"]<old_header["height"]
  photo("after-closed")
  menu_open();items=panel.get_by_role("menuitem")
  assert items.all_inner_texts()==["Dashboard","Programs","Templates","Settings"]
  expect(items.nth(0)).to_have_attribute("aria-current","page")
  expect(items.nth(0)).to_be_focused()
  photo("after-open")
  page.keyboard.press("ArrowDown");expect(items.nth(1)).to_be_focused()
  page.keyboard.press("End");expect(items.nth(3)).to_be_focused()
  page.keyboard.press("Escape");expect(panel).to_have_count(0);expect(trigger).to_be_focused()
  menu_open();page.locator("main .hero").click(position={"x":5,"y":5});expect(panel).to_have_count(0)
  menu_open();choose(1);expect(page.get_by_role("heading",name="Programs",exact=True)).to_be_visible()
  menu_open();expect(panel.get_by_role("menuitem").nth(1)).to_have_attribute("aria-current","page");choose(2)
  expect(page.get_by_role("heading",name="Templates",exact=True)).to_be_visible()
  menu_open();choose(3);expect(page.get_by_role("heading",name="Settings",exact=True)).to_be_visible()
  expect(page.locator(".panel.settings select")).to_have_count(3);photo("settings")
  # Menu and globe selection work in each locale, and each menu can return
  # to the current dashboard without needing desktop tabs/gear.
  for idx,labels in [(1,["Dashboard","Mga Programa","Mga Template","Mga Setting"]),(2,["Dashboard","Mga Programa","Mga Template","Mga Setting"]),(3,["Panginot na pahina","Mga programa","Mga modelo nin programa","Mga setting"]),(0,["Dashboard","Programs","Templates","Settings"])]:
   globe(idx);menu_open();items=panel.get_by_role("menuitem")
   assert items.all_inner_texts()==labels,items.all_inner_texts()
   if idx==3:photo("Bikol-menu")
   choose(0)
   menu_open();expect(panel.get_by_role("menuitem").nth(0)).to_have_attribute("aria-current","page");choose(3)
  menu_open();choose(0);b("Sacrament Meeting").click()
  page.get_by_label("Title",exact=True).fill("QA Mobile Menu Program")
  expect(page.locator(".attendance-field input")).to_have_value("")
  b("Preview & print").click();expect(page.locator("article").first).to_contain_text("QA Mobile Menu Program")
  expect(page.locator(".preview-toolbar")).to_be_visible()
  b("Back").click();b("Conduct").click();expect(page.locator(".conductTimer")).to_be_visible()
  assert page.locator("header").count()==0
  page.goto(ORIGIN,wait_until="domcontentloaded");expect(b("Sacrament Meeting")).to_be_visible()
  dismiss_advisory(page)
  expect(page.get_by_role("button",name=re.compile("QA Mobile Menu Program")).first).to_be_visible()
 else:
  expect(trigger).to_be_hidden();expect(page.locator("header nav")).to_be_visible()
  expect(page.locator(".desktop-ward-settings")).to_be_visible()
  expect(page.locator(".languageToggle span")).to_be_visible()
  new_header_layout=[page.locator(sel).bounding_box() for sel in ["header","header .brand","header nav","header .languageToggle"]]
  for before,after in zip(old_header_layout,new_header_layout):
   assert all(abs(before[k]-after[k])<1.5 for k in ("x","y","width","height")),(before,after)
  photo("after-desktop-unchanged")
  b("Programs").click();expect(page.get_by_role("heading",name="Programs",exact=True)).to_be_visible()
  b("Templates").click();expect(page.get_by_role("heading",name="Templates",exact=True)).to_be_visible()
  page.locator(".desktop-ward-settings").click();expect(page.get_by_role("heading",name="Settings",exact=True)).to_be_visible()
  globe(3);expect(page.get_by_role("heading",name="Mga setting",exact=True)).to_be_visible()
  globe(0)
 assert not errors,errors
 (out/f"nav-{browser_name}-{width}-result.json").write_text(json.dumps({"pass":True,"width":width,"mobile":width<768,"errors":errors},indent=2))
 c.close();browser.close()

def nav_offline(engine):
 browser=engine.launch()
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="allow")
 page=c.new_page()
 page.goto(ORIGIN+"/__nav_switch?old=1",wait_until="domcontentloaded")
 page.goto(ORIGIN,wait_until="domcontentloaded")
 expect(page.get_by_role("button",name="Sacrament Meeting",exact=True)).to_be_visible(timeout=30000)
 dismiss_advisory(page)
 page.wait_for_function("navigator.serviceWorker.ready.then(()=>caches.keys()).then(a=>a.includes('ward-bikol-planner-37e75b7d3007'))",timeout=30000)
 page.get_by_role("button",name="Sacrament Meeting",exact=True).click()
 page.get_by_label("Title",exact=True).fill("QA Saved Before Mobile Nav")
 page.get_by_role("button",name="Back",exact=True).click()
 expect(page.get_by_role("button",name=re.compile("QA Saved Before Mobile Nav"))).to_be_visible()
 page.evaluate("fetch('/__nav_switch?old=0')")
 page.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
 page.wait_for_function("(async()=>!!(await navigator.serviceWorker.getRegistration())?.waiting || (await caches.keys()).some(x=>x.startsWith('ward-bikol-nav-')))()",timeout=30000)
 page.close();page=c.new_page();page.goto(ORIGIN,wait_until="domcontentloaded")
 expect(page.locator(".ward-mobile-nav-toggle")).to_be_visible(timeout=30000)
 page.wait_for_function("(async()=>{const r=await navigator.serviceWorker.getRegistration();return r.active?.state==='activated'&&navigator.serviceWorker.controller===r.active})()",timeout=30000)
 page.wait_for_function("caches.keys().then(a=>a.some(x=>x.startsWith('ward-bikol-nav-'))&&!a.includes('ward-bikol-planner-37e75b7d3007'))",timeout=30000)
 page.close();c.set_offline(True);page=c.new_page();page.goto(ORIGIN,wait_until="domcontentloaded")
 # A new tab has a new sessionStorage; the real advisory remains intact.
 dismiss_advisory(page)
 expect(page.locator(".ward-mobile-nav-toggle")).to_be_visible(timeout=15000)
 expect(page.get_by_role("button",name=re.compile("QA Saved Before Mobile Nav"))).to_be_visible()
 page.locator(".ward-mobile-nav-toggle").click()
 page.get_by_role("menuitem",name="Programs",exact=True).click()
 expect(page.get_by_role("heading",name="Programs",exact=True)).to_be_visible()
 page.screenshot(path=str(out/"nav-offline-saved-program.png"))
 c.set_offline(False);c.close();browser.close()

with sync_playwright() as p:
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:
  run(p.chromium,"chromium",width,height)
 interface(p.chromium)
 locale_precedence(p.chromium)
 review_toolbar(p.chromium)
 attendance_design(p.chromium)
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:mobile_header(p.chromium,'chromium',width,height)
 mobile_header(p.webkit,'webkit',390,844)
 mobile_header(p.webkit,'webkit',768,1024)
 nav_offline(p.chromium)
print("Central Bikol draft: four actual viewport output, official hymn identity, date/attendance, script, handout, PDF, clipboard, existing languages, saved program and interface checks passed.")
