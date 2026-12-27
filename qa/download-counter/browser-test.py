import json,pathlib,re
from playwright.sync_api import sync_playwright,expect
OUT=pathlib.Path("counter-evidence");OUT.mkdir(exist_ok=True)
ORIGIN="http://127.0.0.1:8791"
TAG="v0.2.5-rn-preview.1"
VERIFIED=json.loads(pathlib.Path("download-counter-review/verified-release.json").read_text())
SIZE=f"{VERIFIED['bytes']/1e6:.1f} MB"
def open_page(c,url,wait_count=False):
 page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
 page.goto(url,wait_until="networkidle")
 got=page.get_by_role("button",name="Got it",exact=True)
 if got.count():got.click()
 footer=page.locator("#android-download");expect(footer).to_be_visible()
 if wait_count:expect(footer.locator("[data-apk-download-count]")).not_to_contain_text("Checking")
 footer.scroll_into_view_if_needed()
 return page,footer,errors
def screenshot(page,footer,prefix,width):
 footer.scroll_into_view_if_needed()
 page.screenshot(path=str(OUT/f"{prefix}-{width}.png"))
 footer.screenshot(path=str(OUT/f"{prefix}-footer-{width}.png"))
with sync_playwright() as p:
 browser=p.chromium.launch()
 api=browser.new_context().request
 actual=api.get(ORIGIN+"/api/apk-download-count").json()
 (OUT/"actual-api-response.json").write_text(json.dumps(actual,indent=2))
 print("ACTUAL GITHUB PUBLIC COUNTS",actual)
 assert actual["status"] in ["ok","stale","unavailable"]
 expected=next((x["downloads"] for x in actual["counts"] if x["tag"]==TAG),None)
 sizes={}
 for width,height in [(320,760),(390,844),(1366,900)]:
  def context():return browser.new_context(viewport={"width":width,"height":height},service_workers="block")
  c=context();page,footer,errors=open_page(c,ORIGIN+"/__original")
  old=footer.locator("a.apk-download").bounding_box();assert old and not errors
  expect(page.locator("#root footer > svg.lucide-cloud-off")).to_be_visible()
  screenshot(page,footer,"original",width);c.close()
  c=context();page,footer,errors=open_page(c,ORIGIN+"/__before",True)
  before=footer.locator("a.apk-download").bounding_box();assert before and not errors
  expect(page.locator("#root footer > svg.lucide-cloud-off")).not_to_be_visible()
  screenshot(page,footer,"before",width);c.close()
  c=context();page,footer,errors=open_page(c,ORIGIN,True)
  button=footer.locator("a.apk-download")
  count=footer.locator("[data-apk-download-count]")
  expect(count).to_be_visible();expect(count).to_contain_text("Includes repeats")
  expect(count).to_have_attribute("title","GitHub total APK downloads include repeats, not unique installers.")
  if expected is not None:expect(count).to_contain_text(f"{expected:,}"+(" download" if expected==1 else " downloads"))
  else:expect(count).to_contain_text("Downloads unavailable")
  expect(button).to_have_text("Download Android app")
  expect(footer.get_by_role("link",name="Download Android app",exact=True)).to_be_visible()
  expect(button.locator("svg[data-android-icon]")).to_be_visible()
  expect(button.locator("svg[data-android-icon]")).to_have_attribute("aria-hidden","true")
  expect(page.locator("#root footer > svg.lucide-cloud-off")).not_to_be_visible()
  expect(page.locator(".planner-footer-contact").get_by_text("Stored on this device · Unofficial planning tool",exact=True)).to_be_visible()
  expect(footer).to_contain_text("v0.2.5 preview · "+SIZE)
  expect(footer).to_contain_text("Back up first. Update without uninstalling.")
  expect(footer.get_by_text("Not on Google Play.",exact=True)).not_to_be_visible()
  expect(footer.get_by_role("link",name="Release notes",exact=True)).to_have_attribute("title","Release notes and checksums")
  expect(footer.get_by_role("link",name="Release notes",exact=True)).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/tag/"+TAG)
  expect(footer.get_by_role("link",name="Previous v0.2.4",exact=True)).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/tag/v0.2.4-rn-preview.1")
  expect(footer.get_by_role("link",name="Previous v0.2.4",exact=True)).to_be_visible()
  expect(footer.get_by_role("link",name="Older React Native",exact=True)).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/tag/v0.2.0-rn-preview.1")
  expect(footer.get_by_role("link",name="Older React Native",exact=True)).to_be_visible()
  expect(footer.get_by_role("link",name="Older Flutter",exact=True)).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/tag/v0.1.1-preview.2")
  expect(footer.get_by_role("link",name="Older Flutter",exact=True)).to_be_visible()
  expect(button).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/download/"+TAG+"/Ward-Planner-React-Native.apk")
  after=button.bounding_box()
  sizes[str(width)]={"original":old,"before":before,"after":after}
  print("BUTTON ORIGINAL/BEFORE/AFTER",width,old,before,after)
  assert abs(after["width"]-old["width"])<=4,(width,old,after)
  if width<=550:assert after["x"]>=13.5 and width-after["x"]-after["width"]>=13.5,(width,after)
  assert after["height"]>=old["height"]-8,(width,old,after)
  assert abs(after["width"]-before["width"])<=1 and abs(after["height"]-before["height"])<=1 and abs(after["x"]-before["x"])<=1,(width,before,after)
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
  assert count.count()==1 and not errors,errors
  assert footer.locator("details[data-previous-apk-versions]").count()==0
  screenshot(page,footer,"actual",width);c.close()
 (OUT/"button-size-comparison.json").write_text(json.dumps(sizes,indent=2))
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="block")
 page=c.new_page();requests=[]
 page.route("**/api/apk-download-count",lambda r:(requests.append(r.request.url),r.fulfill(json={"status":"ok","counts":[{"tag":TAG,"downloads":4},{"tag":"v0.2.6-rn-preview.1","downloads":0}]})))
 page.goto(ORIGIN,wait_until="networkidle")
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 count=page.locator("[data-apk-download-count]");expect(count).to_contain_text("4 downloads")
 page.locator("#android-download a.apk-download").evaluate("(el)=>{el.href=el.href.replace('v0.2.5-rn-preview.1','v0.2.6-rn-preview.1')}")
 expect(count).to_contain_text("0 downloads");expect(page.locator("#android-download")).to_contain_text("v0.2.6 preview")
 assert len(requests)==1
 c.close()
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="block")
 page=c.new_page();page.route("**/api/apk-download-count",lambda r:r.fulfill(status=503,json={"status":"unavailable","counts":[]}))
 page.goto(ORIGIN,wait_until="networkidle")
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 expect(page.locator("[data-apk-download-count]")).to_contain_text("Downloads unavailable")
 expect(page.locator("#android-download a.apk-download")).to_have_attribute("href",re.compile(TAG))
 page.locator("#android-download").screenshot(path=str(OUT/"simulated-unavailable.png"))
 c.close();browser.close()
print("Original dimension restoration, Android icon, actual counts, links, mobile/desktop layout, version matching and unavailable tests passed.")
