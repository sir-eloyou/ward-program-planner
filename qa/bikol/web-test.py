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
 assert "undefined" not in p.inner_text() and "{speaker}" not in p.inner_text()
 snap("Bikol-script",p)
 button("Handout").click();expect(p).to_contain_text("An Paratubos Nagadan");snap("Bikol-handout",p)
 button("Back").click()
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
  assert "An Paratubos Nagadan" in pdf_text and "Attendance: 10" in pdf_text,pdf_text
  (out/(prefix+"-mixed-Bikol-hymn.txt")).write_text(pdf_text)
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
 page.get_by_text("QA Bikol Review",exact=True).first.click()
 expect(page.get_by_label("Program language",exact=True)).to_have_value("3")
 p=preview("Agenda");expect(p).to_contain_text("An Paratubos Nagadan");expect(p).to_contain_text("Attendance")
 snap("reopened-persisted-Bikol",p)
 check_no_overflow()
 assert not errors,errors
 assert not external,external
 (out/(prefix+"-result.json")).write_text(json.dumps({"pass":True,"browser":browser_name,"width":width,"height":height,"errors":errors,"externalRequests":external},indent=2))
 browser.close()
with sync_playwright() as p:
 run(p.chromium,"chromium",390,844)
 run(p.webkit,"webkit",1024,768)
