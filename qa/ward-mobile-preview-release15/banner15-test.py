"""Real browser tests, exact previous public shell -> review candidate. No production writes or external fetches."""
import pathlib,threading,json,gzip,base64,re
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent; OUT=R/"proof";OUT.mkdir(exist_ok=True)
P=json.loads((OUT/"banner-proof.json").read_text())
OLD=P["base"];NEW=P["revision"]
state={"new":False,"future":False};ORIGIN="http://127.0.0.1:8856"
COUNTER=P["sourceMetadata"]
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/("candidate" if state["new"] else "base/candidate")),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header("Cache-Control","no-cache");super().end_headers()
 def do_GET(self):
  if self.path=="/api/apk-download-count":
   b=json.dumps({"status":"ok","scope":"public-primary-apk-downloads","totalDownloads":335 if state["new"] else 331,"checkedAt":"2026-12-30T00:35:00Z","counts":[]}).encode()
   self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b);return
  # Simulated NEXT release in test server only. Not present in deployable candidate.
  if state["future"] and self.path=="/assets/"+COUNTER:
   s=(R/"candidate/assets"/COUNTER).read_text() .replace('priorTags=["v0.2.14-rn-preview.1"','priorTags=["v0.2.15-rn-preview.1","v0.2.14-rn-preview.1"').replace('publishedTag="v0.2.15-rn-preview.1",publishedBytes=67133823','publishedTag="v0.2.16-rn-preview.1",publishedBytes=70000000').replace('aliasName="Ward-Planner-v0.2.15.apk"','aliasName="Ward-Planner-v0.2.16.apk"')
   b=s.encode();self.send_response(200);self.send_header("Content-Type","application/javascript");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(("127.0.0.1",8856),H);threading.Thread(target=server.serve_forever,daemon=True).start()
def context(b,w,h,sw="allow"):
 ctx=b.new_context(viewport={"width":w,"height":h},reduced_motion="reduce",service_workers=sw,color_scheme="light")
 ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith((ORIGIN,"data:","blob:")) else r.abort())
 return ctx
def ready(p,rev):
 expect(p.locator("#root .hero")).to_be_visible(timeout=30000);expect(p.locator('meta[name=ward-release]')).to_have_attribute("content",rev)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!="accepted":p.locator(".planner-advisory").get_by_role("button",name="Got it",exact=True).click()
def nav(p,name):
 if name=="Settings":b=p.locator(".desktop-ward-settings")
 else:b=p.locator(".desktop-ward-nav").get_by_role("button",name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator(".ward-mobile-nav-toggle").click();p.locator(".ward-mobile-nav-panel").get_by_role("menuitem",name=name,exact=True).click()
def banner(p):return p.locator("#ward-android-release-banner")
def bounds(p):
 assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),p.viewport_size
 bx=banner(p).bounding_box();assert bx and bx["x"]>=0 and bx["x"]+bx["width"]<=p.viewport_size["width"]+1
 for target in [".ward-release-download",".ward-release-guide",".ward-release-dismiss"]:
  x=banner(p).locator(target).bounding_box()
  assert x and x["height"]>=43 and x["x"]>=bx["x"]-1 and x["x"]+x["width"]<=bx["x"]+bx["width"]+1,(target,x,bx)
def validate(p,version="v0.2.15",size="67.1 MB"):
 b=banner(p);expect(b).to_have_count(1);expect(b).to_be_visible()
 expect(b.locator(".ward-release-version")).to_have_text(version)
 expect(b.locator(".ward-release-download")).to_have_text("Download APK · "+size)
 url="https://github.com/sir-eloyou/ward-program-planner/releases/download/"+version+"-rn-preview.1/Ward-Planner-"+version+".apk"
 expect(b.locator(".ward-release-download")).to_have_attribute("href",url)
 expect(p.locator("#android-download a.apk-download")).to_have_attribute("href",url)
 assert p.evaluate("document.querySelector('#ward-android-release-banner').nextElementSibling===document.querySelector('#root .hero')")
 expect(b.locator(".ward-release-already")).to_contain_text("Already on "+version)
 bounds(p);return b
def sw_cache(p,rev):
 p.wait_for_function("""async rev=>{if(!navigator.serviceWorker.controller)return false;const c=await caches.open(rev);const r=await c.match('/index.html');return r&&(await r.text()).includes('name="ward-release" content="'+rev+'"')}""",arg=rev,timeout=30000)
def check_guide(p,version="v0.2.15"):
 b=banner(p);g=b.get_by_role("button",name="Update guide",exact=True);panel=b.locator("#ward-android-release-guide")
 expect(g).to_have_attribute("aria-expanded","false");expect(panel).to_be_hidden()
 g.click();expect(g).to_have_attribute("aria-expanded","true");expect(panel).to_be_visible()
 for t in ["APK could not be verified","Open the official APK link in Chrome.","Open the APK from Downloads.","Tap Update in the Android installer.","Do not uninstall.","Do not bypass security checks.","Installed version in Settings"]:
  expect(panel).to_contain_text(t)
 expect(panel.locator(".ward-release-notes")).to_have_attribute("href","https://github.com/sir-eloyou/ward-program-planner/releases/tag/"+version+"-rn-preview.1")
 bounds(p);return g
def no_banner(p):expect(banner(p)).to_have_count(0)
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=["--no-sandbox"])
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  state.update(new=False,future=False);ctx=context(browser,w,h);p=ctx.new_page();p.set_default_timeout(20000)
  errors=[];p.on("pageerror",lambda e:errors.append(str(e)))
  p.goto(ORIGIN);ready(p,OLD);old=validate(p,"v0.2.14","67.1 MB");old.get_by_role("button",name="Dismiss release notice for v0.2.14",exact=True).click();no_banner(p);p.get_by_role("button",name="Sacrament Meeting",exact=True).first.click()
  p.get_by_label("Title",exact=True).fill("Synthetic retained program")
  p.locator(".attendance-field input").fill("12")
  p.get_by_role("button",name="Back",exact=True).click();nav(p,"Home")
  sw_cache(p,OLD);expect(p.locator('#android-download [data-apk-download-count] strong')).to_contain_text("331 total downloads")
  state["new"]=True;p.reload(wait_until="domcontentloaded");ready(p,NEW);b=validate(p);sw_cache(p,NEW)
  expect(p.locator('#android-download [data-apk-download-count] strong')).to_contain_text("335 total downloads")
  expect(b.locator(".ward-release-title")).to_have_text("Latest Android release")
  b.screenshot(path=str(OUT/f"banner-{w}-light.png"))
  p.screenshot(path=str(OUT/f"home-{w}-light.png"),full_page=False)
  g=check_guide(p)
  b.screenshot(path=str(OUT/f"guide-{w}-light.png"));g.click();expect(g).to_have_attribute("aria-expanded","false")
  # Actual device-local appearance preference used by the app.
  p.evaluate("window.wardAppearance.set('dark')");expect(p.locator("html")).to_have_attribute("data-ward-theme","dark")
  bounds(p);b.screenshot(path=str(OUT/f"banner-{w}-dark.png"));g=check_guide(p);b.screenshot(path=str(OUT/f"guide-{w}-dark.png"));g.click()
  p.evaluate("window.wardAppearance.set('light')")
  # Program, attendance, navigation unaffected, banner only Home.
  nav(p,"Programs");no_banner(p);entry=p.locator(".wp-entry").filter(has_text="Synthetic retained program");expect(entry).to_have_count(1);entry.locator(".wp-title").click();expect(p.get_by_label("Title",exact=True)).to_have_value("Synthetic retained program");expect(p.locator(".attendance-field input")).to_have_value("12");no_banner(p);p.get_by_role("button",name="Back",exact=True).click()
  nav(p,"Members");no_banner(p);nav(p,"Settings");no_banner(p);nav(p,"Home");b=validate(p)
  # Offline reload must preserve saved programs and show last-known release, not a false new update.
  ctx.set_offline(True);p.reload(wait_until="domcontentloaded");ready(p,NEW);b=validate(p);expect(b.locator(".ward-release-offline")).to_have_text("Offline · Last known release")
  expect(p.locator('#android-download [data-apk-download-count] strong')).to_contain_text("335 total downloads (last known)")
  nav(p,"Programs");expect(p.locator(".wp-entry").filter(has_text="Synthetic retained program")).to_have_count(1);no_banner(p)
  ctx.set_offline(False);nav(p,"Home");b=validate(p)
  # Dismissal is per this exact release, persists ordinary refresh, footer remains.
  b.get_by_role("button",name="Dismiss release notice for v0.2.15",exact=True).click();no_banner(p)
  assert p.evaluate("localStorage.getItem('ward-android-release-banner-dismissed-v1')")=="v0.2.15-rn-preview.1"
  p.reload(wait_until="domcontentloaded");ready(p,NEW);no_banner(p);expect(p.locator("#android-download a.apk-download")).to_be_visible()
  # Print never includes the release banner; shared reader never receives it.
  doc={"l":0,"title":"Synthetic shared handout","meta":"Review only","script":False,"rows":[["Opening hymn","#2 · The Spirit of God"]]}
  encoded=base64.urlsafe_b64encode(gzip.compress(json.dumps(doc).encode())).decode().rstrip("=");p.goto(ORIGIN+"/#program-v1="+encoded)
  expect(p.locator("article.sharedPaper")).to_be_visible(timeout=20000);no_banner(p)
  expect(p.locator("article.sharedPaper a.ward-hymn-link")).to_have_attribute("href","https://www.churchofjesuschrist.org/study/manual/hymns/the-spirit-of-god?lang=eng")
  p.get_by_role("button",name="Fullscreen handout",exact=True).click();expect(p.locator("dialog.ward-fullscreen-handout")).to_be_visible();p.get_by_role("button",name="Close",exact=True).click();expect(p.locator("dialog.ward-fullscreen-handout")).to_have_count(0)
  assert not errors,errors;ctx.close();print("PASS",w,h,"light/dark, expandable guide, verified official metadata, retention, navigation, offline, dismiss, shared reader",flush=True)
 # Separate simulated NEXT release: previous dismissed version must not suppress next release.
 # Only local fixture response is changed, not deployed assets or real release metadata.
 state.update(new=True,future=True);ctx=context(browser,390,844,"block");ctx.add_init_script("localStorage.setItem('ward-android-release-banner-dismissed-v1','v0.2.15-rn-preview.1')")
 p=ctx.new_page();p.goto(ORIGIN);ready(p,NEW);b=validate(p,"v0.2.16","70.0 MB");expect(b.locator(".ward-release-title")).to_have_text("Latest Android release");expect(b.locator(".ward-release-description")).to_have_text("See the official release notes for fixes and changes.");check_guide(p,"v0.2.16")
 # Reject injected arbitrary URLs rather than presenting them as official metadata.
 p.locator("#android-download a.apk-download").evaluate("(a)=>a.href='https://example.invalid/fake.apk'");no_banner(p)
 p.locator("#android-download a.apk-download").evaluate("(a)=>a.href='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.16-rn-preview.1/Ward-Planner-v0.2.16.apk'");validate(p,"v0.2.16","70.0 MB")
 p.emulate_media(media="print");expect(banner(p)).to_be_hidden();p.emulate_media(media="screen")
 ctx.close();browser.close()
server.shutdown();print("PASS simulated next-release reappearance, generic verified metadata copy, malicious link denial, print hidden")
