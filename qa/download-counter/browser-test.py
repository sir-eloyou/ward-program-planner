import json,pathlib,re
from playwright.sync_api import sync_playwright,expect
OUT=pathlib.Path("counter-evidence");OUT.mkdir(exist_ok=True)
ORIGIN="http://127.0.0.1:8791"
TAG="v0.2.4-rn-preview.1"
with sync_playwright() as p:
 browser=p.chromium.launch()
 api=browser.new_context().request
 actual=api.get(ORIGIN+"/api/apk-download-count").json()
 (OUT/"actual-api-response.json").write_text(json.dumps(actual,indent=2))
 print("ACTUAL GITHUB PUBLIC COUNTS",actual)
 assert actual["status"] in ["ok","stale","unavailable"]
 expected=next((x["downloads"] for x in actual["counts"] if x["tag"]==TAG),None)
 for width,height in [(390,844),(1366,900)]:
  c=browser.new_context(viewport={"width":width,"height":height},service_workers="block")
  page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(ORIGIN,wait_until="networkidle")
  got=page.get_by_role("button",name="Got it",exact=True)
  if got.count():got.click()
  footer=page.locator("#android-download");footer.scroll_into_view_if_needed()
  count=footer.locator("[data-apk-download-count]")
  expect(count).to_be_visible()
  expect(count).to_contain_text(TAG)
  expect(count).to_contain_text("counts repeats, not unique installers")
  expect(count).not_to_contain_text("checking")
  if expected is not None:expect(count).to_contain_text("Total APK downloads: "+f"{expected:,}")
  else:expect(count).to_contain_text("unavailable")
  expect(footer.locator("a.apk-download")).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/download/"+TAG+"/Ward-Planner-React-Native.apk")
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
  assert count.count()==1 and not errors,errors
  footer.scroll_into_view_if_needed()
  page.screenshot(path=str(OUT/f"actual-{width}.png"),full_page=False)
  footer.screenshot(path=str(OUT/f"actual-footer-{width}.png"))
  c.close()
 # Synthetic fixtures exercise version change, zero and unavailable, never
 # presented as real download counts.
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="block")
 page=c.new_page();requests=[]
 page.route("**/api/apk-download-count",lambda r:(requests.append(r.request.url),r.fulfill(json={"status":"ok","counts":[{"tag":TAG,"downloads":4},{"tag":"v0.2.5-rn-preview.1","downloads":0}]})))
 page.goto(ORIGIN,wait_until="networkidle")
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 count=page.locator("[data-apk-download-count]");expect(count).to_contain_text("Total APK downloads: 4")
 page.locator("#android-download a.apk-download").evaluate("(el)=>{el.href=el.href.replace('v0.2.4-rn-preview.1','v0.2.5-rn-preview.1')}")
 expect(count).to_contain_text("Total APK downloads: 0");expect(count).to_contain_text("v0.2.5-rn-preview.1")
 assert len(requests)==1
 c.close()
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="block")
 page=c.new_page();page.route("**/api/apk-download-count",lambda r:r.fulfill(status=503,json={"status":"unavailable","counts":[]}))
 page.goto(ORIGIN,wait_until="networkidle")
 if page.get_by_role("button",name="Got it",exact=True).count():page.get_by_role("button",name="Got it",exact=True).click()
 expect(page.locator("[data-apk-download-count]")).to_contain_text("Total APK downloads: unavailable")
 expect(page.locator("#android-download a.apk-download")).to_have_attribute("href",re.compile(TAG))
 page.locator("#android-download").screenshot(path=str(OUT/"simulated-unavailable.png"))
 c.close();browser.close()
print("Desktop/mobile actual footer, version matching, zero, unavailable, link and layout passed.")
