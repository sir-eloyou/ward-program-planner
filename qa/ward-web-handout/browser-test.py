"""True browser review from exact production shell; no production writes, external hymn pages never fetched."""
import base64,gzip,json,pathlib,threading,time
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent
OUT=R/"proof";OUT.mkdir(exist_ok=True)
proof=json.loads((OUT/"handout-proof.json").read_text())
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(R/"candidate"),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header("Cache-Control","no-cache");super().end_headers()
 def do_GET(self):
  if self.path=="/api/apk-download-count":
   b=json.dumps({"status":"ok","scope":"public-primary-apk-downloads","totalDownloads":317,"checkedAt":"2026-12-29T22:49:00Z","counts":[]}).encode()
   self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(("127.0.0.1",8844),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin="http://127.0.0.1:8844"
def share_url(doc):
 b=base64.urlsafe_b64encode(gzip.compress(json.dumps(doc,ensure_ascii=False).encode())).decode().rstrip("=")
 return origin+"/#program-v1="+b
def bounds(p):assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),p.viewport_size
def initial(p):
 p.goto(origin);expect(p.locator("#root .hero")).to_be_visible(timeout=30000);expect(p.locator('meta[name=ward-release]')).to_have_attribute("content",proof["revision"])
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!="accepted":p.locator(".planner-advisory").get_by_role("button",name="Got it",exact=True).click()
def nav(p,name):
 if name=="Settings":b=p.locator(".desktop-ward-settings")
 else:b=p.locator(".desktop-ward-nav").get_by_role("button",name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator(".ward-mobile-nav-toggle").click();p.locator(".ward-mobile-nav-panel").get_by_role("menuitem",name=name,exact=True).click()
def check_link(item,url):
 expect(item).to_have_attribute("href",url)
 expect(item).to_have_attribute("target","_blank")
 expect(item).to_have_attribute("rel","noopener noreferrer")
 expect(item).to_have_attribute("referrerpolicy","no-referrer")
def fullscreen(p,article,photo,touch=False,close="button"):
 before=p.evaluate("({x:scrollX,y:scrollY,url:location.href})")
 if touch:
  pos=article.locator("h2").bounding_box();assert pos
  for _ in range(2):p.touchscreen.tap(pos["x"]+pos["width"]/2,pos["y"]+pos["height"]/2)
 else:p.get_by_role("button",name="Fullscreen handout",exact=True).last.click()
 d=p.locator("dialog.ward-fullscreen-handout")
 expect(d).to_be_visible()
 p.wait_for_function("""()=>{let d=document.querySelector('.ward-fullscreen-handout'),s=d?.querySelector('.ward-fullscreen-stage'),a=d?.querySelector('article');if(!s||!a)return false;let r=a.getBoundingClientRect(),v=s.getBoundingClientRect();return r.width<=v.width+1&&r.height<=v.height+1&&r.left>=v.left-1&&r.right<=v.right+1&&r.top>=v.top-1&&r.bottom<=v.bottom+1}""")
 assert d.locator("article").inner_text()==article.inner_text()
 expect(d.locator("article a.ward-hymn-link")).to_have_count(article.locator("a.ward-hymn-link").count())
 expect(d.locator(".ward-fullscreen-zoom-level")).to_have_text("100%")
 expect(d.locator(".ward-fullscreen-title")).to_have_css("background-color","rgba(0, 0, 0, 0)")
 p.screenshot(path=str(OUT/(photo+"-fullscreen.png")),full_page=False)
 if touch:
  box=d.locator(".ward-fullscreen-stage").bounding_box();assert box
  x=box["x"]+box["width"]/2;y=box["y"]+box["height"]/2
  c=p.context.new_cdp_session(p)
  c.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":x-20,"y":y,"id":0},{"x":x+20,"y":y,"id":1}]})
  c.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":x-45,"y":y,"id":0},{"x":x+45,"y":y,"id":1}]})
  c.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
  p.wait_for_function("parseInt(document.querySelector('.ward-fullscreen-zoom-level').textContent)>120")
  d.get_by_role("button",name="Fit",exact=True).click()
 d.get_by_role("button",name="Zoom in").click();expect(d.locator(".ward-fullscreen-zoom-level")).to_have_text("125%")
 p.screenshot(path=str(OUT/(photo+"-zoom.png")),full_page=False)
 d.get_by_role("button",name="Fit",exact=True).click();expect(d.locator(".ward-fullscreen-zoom-level")).to_have_text("100%")
 if close=="escape":p.keyboard.press("Escape")
 elif close=="back":p.go_back(wait_until="commit")
 else:d.get_by_role("button",name="Close",exact=True).click()
 expect(d).to_have_count(0)
 expect(article).to_be_visible();assert p.url==before["url"];bounds(p)
 assert p.evaluate("Math.abs(scrollY-"+str(before["y"])+")<3")
def dark(p):
 p.evaluate("document.documentElement.setAttribute('data-ward-theme','dark')")
def context(browser,width,height,touch=False):
 ctx=browser.new_context(viewport={"width":width,"height":height},device_scale_factor=1,is_mobile=touch,has_touch=touch,reduced_motion="reduce",service_workers="allow")
 ctx.grant_permissions(["clipboard-read","clipboard-write"],origin=origin)
 ctx.route("**/*",lambda route:route.continue_() if route.request.url.startswith((origin,"data:","blob:")) else route.abort())
 return ctx
# Existing HTML-free two-column shared document shape, plus a synthetic manual/tampered row.
eng={"l":0,"title":"Sample public worship program","meta":"January 3 · 09:00","script":False,"paperStyle":{"frame":2,"mark":1},"rows":[["Opening hymn","#2 · The Spirit of God"],["Speaker","Sample speaker"],["Sacrament hymn","#169 · As Now We Take the Sacrament"],["Closing hymn","#1 · The Morning Breaks"],["Announcements","Welcome to the meeting"],["Closing prayer","Sample participant"]]}
expected=["https://www.churchofjesuschrist.org/study/manual/hymns/the-spirit-of-god?lang=eng","https://www.churchofjesuschrist.org/study/manual/hymns/as-now-we-take-the-sacrament?lang=eng","https://www.churchofjesuschrist.org/study/manual/hymns/the-morning-breaks?lang=eng"]
def open_shared(p,doc):
 p.goto(share_url(doc));expect(p.locator("#root article.sharedPaper")).to_be_visible(timeout=30000)
 if p.locator(".planner-advisory").count():p.locator(".planner-advisory").get_by_role("button",name="Got it",exact=True).click()
 return p.locator("#root article.sharedPaper")
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=["--no-sandbox"])
 for w,h,touch,closing in [(390,844,True,"back"),(768,1024,True,"button"),(1366,900,False,"escape")]:
  ctx=context(browser,w,h,touch);p=ctx.new_page();p.set_default_timeout(15000);errors=[];p.on("pageerror",lambda err:errors.append(str(err)))
  initial(p)
  p.get_by_role("button",name="Sacrament Meeting",exact=True).first.click();p.get_by_label("Title",exact=True).fill("Synthetic handout study")
  p.get_by_role("button",name="Back",exact=True).click()
  # Prepare non-sensitive test data in the browser-only existing program model.
  p.evaluate("""async()=>{let db=await new Promise((ok,bad)=>{let r=indexedDB.open('ward-planner');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});await new Promise((ok,bad)=>{let tx=db.transaction('state','readwrite'),s=tx.objectStore('state'),r=s.get(1);r.onsuccess=()=>{let v=r.result,i=v.list.find(x=>x.title==='Synthetic handout study');if(!i){bad(Error('fixture missing'));return}i.programLanguage=0;i.roles[0]='Sample role';let first=i.items.find(x=>x.k===2),second=i.items.find(x=>x.k===5),last=i.items.find(x=>x.k===10);first.num=['2','2','2'];first.text=['The Spirit of God','Espiritu ng Diyos','Ang Espiritu sa Dios'];first.notes='PRIVATE_NOTE_EXCLUDE';second.num=['169','99','98'];second.text=['As Now We Take the Sacrament','Habang Aming Tinatanggap','Karon sa Atong Pag-ambit sa Sakramento'];last.num=['1','',''];last.text=['The Morning Breaks','',''];s.put(v)};tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}""")
  p.reload(wait_until="domcontentloaded");expect(p.locator("#root .hero")).to_be_visible()
  nav(p,"Programs");p.locator(".wp-entry").filter(has_text="Synthetic handout study").locator(".wp-title").click()
  p.get_by_role("button",name="Preview & print",exact=True).click()
  paper=p.locator(".preview-layout article[data-ward-handout]")
  expect(paper).to_be_visible();bounds(p)
  links=paper.locator("a.ward-hymn-link");expect(links).to_have_count(3)
  for i,url in enumerate(expected):check_link(links.nth(i),url)
  p.screenshot(path=str(OUT/f"local-{w}.png"),full_page=True)
  fullscreen(p,paper,f"local-{w}",False,closing)
  # Print still shows original number/title and no extra print control or visible link styling.
  p.emulate_media(media="print");expect(paper.locator("a.ward-hymn-link").first).to_have_css("text-decoration-line","none")
  assert p.pdf().startswith(b"%PDF");p.emulate_media(media="screen")
  # Actual Share copy fallback path; outbound short-link network blocked by route.
  p.locator(".preview-share").click();p.get_by_role("button",name="Copy link",exact=True).click()
  p.wait_for_function("async()=>((await navigator.clipboard.readText()).includes('#program-v1='))",timeout=30000)
  actual=p.evaluate("navigator.clipboard.readText()")
  data=json.loads(gzip.decompress(base64.urlsafe_b64decode(actual.split("#program-v1=")[1]+"===")))
  assert "PRIVATE_NOTE_EXCLUDE" not in json.dumps(data) and data["script"] is False
  assert any(row==["Opening hymn","#2 · The Spirit of God"] for row in data["rows"])
  p.goto(actual);expect(p.locator("#root article.sharedPaper")).to_be_visible();expect(p.locator("#root article.sharedPaper a.ward-hymn-link")).to_have_count(3)
  # Old shared payload compatibility, no arbitrary href or unidentified hymn rows.
  article=open_shared(p,eng);bounds(p)
  links=article.locator("a.ward-hymn-link");expect(links).to_have_count(3)
  for i,url in enumerate(expected):check_link(links.nth(i),url)
  p.screenshot(path=str(OUT/f"shared-{w}.png"),full_page=True)
  if w==768:dark(p)
  fullscreen(p,article,f"shared-{w}",touch,closing)
  # Desktop double-click also enters fullscreen and button closes without changing route.
  if not touch:
   article.locator("h2").dblclick();expect(p.locator("dialog.ward-fullscreen-handout")).to_be_visible()
   p.get_by_role("button",name="Close",exact=True).click();expect(p.locator("dialog.ward-fullscreen-handout")).to_have_count(0)
  assert not errors,errors;ctx.close();print("PASS",w,h,"local and shared real browser: verified hyperlinks, print, actual share, fullscreen fit, zoom, history/Escape/close",flush=True)
 # Check exact language and edition resolution on shared documents; no personal data.
 ctx=context(browser,390,844);p=ctx.new_page();
 docs=[
  (1,["Pambungad na himno","#2 · Espiritu ng Diyos"],"https://www.churchofjesuschrist.org/study/manual/hymns/the-spirit-of-god?lang=tgl"),
  (2,["Pangbukas nga himno","#2 · Ang Espiritu sa Dios"],"https://www.churchofjesuschrist.org/study/manual/hymns/the-spirit-of-god?lang=ceb"),
  (1,["Pambungad na himno","English · #2 · The Spirit of God"],expected[0]),
  (0,["Opening hymn","Tagalog · #2 · Espiritu ng Diyos"],"https://www.churchofjesuschrist.org/study/manual/hymns/the-spirit-of-god?lang=tgl"),
  (0,["Opening hymn","#1001 · Come, Thou Fount of Every Blessing"],"https://www.churchofjesuschrist.org/study/music/hymns-for-home-and-church/come-thou-fount-of-every-blessing?lang=eng"),
 ]
 for lang,row,url in docs:
  doc={**eng,"l":lang,"rows":[row]};a=open_shared(p,doc);check_link(a.locator("a.ward-hymn-link"),url)
 # English shared document with known explicit Bikol hymn, using the bundled verified manifest.
 doc={**eng,"rows":[["Opening hymn","Bikol (Bicolano) · #21 · Dios, Ama, Dangoda Man"]]}
 a=open_shared(p,doc);check_link(a.locator("a.ward-hymn-link"),"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/god-our-father-hear-us-pray?lang=bik")
 doc={**eng,"l":3,"rows":[["Himno sa pagbukas","Bikol (Bicolano) · #21 · Dios, Ama, Dangoda Man"]]};a=open_shared(p,doc);check_link(a.locator("a.ward-hymn-link"),"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/god-our-father-hear-us-pray?lang=bik")
 tamper={**eng,"rows":[["Speaker","#2 · The Spirit of God"],["Closing hymn","#1 · Wrong title"],["Closing hymn","#1 · The Morning Breaks · https://example.invalid/"],["Announcements","<img src=x onerror=alert(1)>"]]};a=open_shared(p,tamper);expect(a.locator("a.ward-hymn-link")).to_have_count(0);assert a.get_by_text("<img src=x onerror=alert(1)>",exact=True).count()==1
 doc={**eng,"script":True};a=open_shared(p,doc);expect(a.locator("a.ward-hymn-link")).to_have_count(0);expect(p.locator(".ward-fullscreen-trigger")).to_have_count(0)
 ctx.close();browser.close()
 server.shutdown()
 print("PASS language/edition mapping and conductor text unchanged")
