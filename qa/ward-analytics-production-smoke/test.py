from playwright.sync_api import sync_playwright,expect
from urllib.parse import urlsplit
import re,pathlib,json
URL="https://ward-program-planner.vercel.app"
REV="ward-refresh-20261230-program-tabs-analytics-21"
TAG="G-JT6MK8GKX9"
OUT=pathlib.Path("production-evidence");OUT.mkdir(exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel="chrome",headless=True,args=["--no-sandbox"])
 c=browser.new_context(viewport={"width":390,"height":844},service_workers="block")
 google=[]
 def intercept(r):
  u=urlsplit(r.request.url)
  if u.hostname in ("www.googletagmanager.com","www.google-analytics.com"):
   google.append(r.request.url)
   if u.hostname=="www.googletagmanager.com":r.fulfill(status=200,content_type="application/javascript",body="window.syntheticGoogleTagLoaded=true;")
   else:r.fulfill(status=204,body="")
  elif r.request.url.startswith(URL+"/"):r.continue_()
  else:r.abort()
 c.route("**/*",intercept)
 p=c.new_page()
 def settings():
  expect(p.locator("#root .hero")).to_be_visible(timeout=30000)
  got=p.get_by_role("button",name="Got it",exact=True)
  if got.count() and got.is_visible():got.click()
  p.locator(".ward-mobile-nav-toggle").click()
  p.get_by_role("menuitem",name="Settings",exact=True).click()
  expect(p.locator("#ward-analytics-card")).to_be_visible()
 p.goto(URL,wait_until="domcontentloaded")
 expect(p.locator("meta[name=ward-release]")).to_have_attribute("content",REV)
 expect(p.locator("meta[name=ward-analytics-mode]")).to_have_attribute("content","live")
 expect(p.locator("#ward-android-release-banner .ward-release-version")).to_have_text("v0.2.16")
 settings();card=p.locator("#ward-analytics-card")
 expect(card.locator(".ward-analytics-status")).to_have_text("Off · No analytics")
 assert len(google)==0 and p.evaluate("window['ga-disable-"+TAG+"']===true")
 card.screenshot(path=str(OUT/"production-default-off.png"))
 p.locator("[data-analytics-choice=test]").click()
 p.reload(wait_until="domcontentloaded");settings()
 expect(card.locator(".ward-analytics-status")).to_have_text("Testing mode · Excluded")
 assert len(google)==0 and p.evaluate("window['ga-disable-"+TAG+"']===true")
 card.screenshot(path=str(OUT/"production-testing-mode.png"))
 p.locator("[data-analytics-choice=on]").click()
 p.wait_for_function("window.syntheticGoogleTagLoaded===true")
 assert len(google)==1
 assert p.evaluate("Array.from(window.dataLayer).some(x=>x[0]==='config'&&x[2].allow_google_signals===false)")
 p.locator("[data-analytics-choice=off]").click()
 assert len(google)==1 and p.evaluate("window['ga-disable-"+TAG+"']===true")
 p.reload(wait_until="domcontentloaded");settings();expect(card.locator(".ward-analytics-status")).to_have_text("Off · No analytics")
 assert len(google)==1
 c.close();browser.close()
(OUT/"result.json").write_text(json.dumps({"revision":REV,"default_off":True,"test_mode_persistent":True,"allowed_mock_load_after_consent":True,"opt_out_persistent":True,"real_google_requests":0},indent=2))
print("PASS actual live production, fresh Off, Testing mode excluded before mock opt-in, off persists, no real Google request")
