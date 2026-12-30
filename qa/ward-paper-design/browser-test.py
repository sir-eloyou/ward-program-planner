"""Paper review: actual browser, synthetic local records and old/new shared links; no production writes."""
import base64,gzip,json,pathlib,threading,subprocess,re,xml.etree.ElementTree as ET
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent
OUT=R/'proof';OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(R/'candidate'),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header("Cache-Control","no-cache");super().end_headers()
 def do_GET(self):
  if self.path=="/api/apk-download-count":
   data=json.dumps({"status":"ok","totalDownloads":317,"checkedAt":"2026-12-29T22:49:00Z","counts":[]}).encode()
   self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(data);return
  return super().do_GET()
server=ThreadingHTTPServer(("127.0.0.1",8868),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin="http://127.0.0.1:8868"
def share_url(doc):
 b=base64.urlsafe_b64encode(gzip.compress(json.dumps(doc,ensure_ascii=False).encode())).decode().rstrip("=")
 return origin+"/#program-v1="+b
def bounds(p,article):
 assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
 assert article.evaluate("(a)=>a.scrollWidth<=a.clientWidth+2"),article.bounding_box()
def context(browser,w,h):
 c=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=1,service_workers="block")
 c.grant_permissions(["clipboard-read","clipboard-write"],origin=origin)
 c.route("**/*",lambda r:r.continue_() if r.request.url.startswith((origin,"data:","blob:")) else r.abort())
 return c
def initial(p):
 p.goto(origin);expect(p.locator("#root .hero")).to_be_visible(timeout=30000)
 if p.locator(".planner-advisory").count():p.locator(".planner-advisory").get_by_role("button",name="Got it",exact=True).click()
def nav(p,name):
 b=p.locator(".desktop-ward-nav").get_by_role("button",name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator(".ward-mobile-nav-toggle").click();p.locator(".ward-mobile-nav-panel").get_by_role("menuitem",name=name,exact=True).click()
def open_shared(p,doc):
 p.goto("about:blank");p.goto(share_url(doc));expect(p.locator("#root article.sharedPaper")).to_be_visible(timeout=30000)
 return p.locator("#root article.sharedPaper")
church="The Church of Jesus Christ of Latter-day Saints"
old={"l":0,"title":"Legacy program","meta":"Legacy Ward · Jan 3","script":False,"paperStyle":{"frame":2,"mark":1},"rows":[["Opening hymn","#2 · The Spirit of God"],["Closing prayer","Sample person"]]}
short={**old,"title":"Sacrament Meeting","meta":"Sample Ward · Example Stake · January 3 · 09:00","paperInfo":{"ward":"Sample Ward","stake":"Example Stake","details":"Sunday, 3 January 2027 · 09:00"},"paperStyle":{"frame":7,"mark":1,"header":1,"columns":0},"rows":[["Presiding","Bishop Sample"],["Opening hymn","#2 · The Spirit of God"],["Opening prayer","Sister Sample"],["Closing prayer","Brother Sample"]]}
long={**short,"paperStyle":{"frame":8,"mark":7,"header":2,"columns":2},"rows":[["Section %02d"%i,"ITEM%02d · Synthetic name and meeting detail."%i] for i in range(1,61)]}
def pdfcheck(p,name,rows):
 path=OUT/name;p.emulate_media(media="print");p.pdf(path=str(path),format="A4",print_background=True,prefer_css_page_size=True);p.emulate_media(media="screen")
 proc=subprocess.run(["pdftotext",str(path),"-"],check=True,capture_output=True,text=True)
 txt=proc.stdout
 compact=" ".join(txt.split());assert all(line.casefold() in compact.casefold() for line in ["The Church of","Jesus Christ","of Latter-day Saints"]) and "Sample Ward" in compact and "Sacrament Meeting" in compact,compact[:500]
 for i in range(1,rows+1):assert f"ITEM{i:02d}" in txt,(i,txt[-500:])
 return txt.count("\f")
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=["--no-sandbox"])
 for w,h in [(390,844),(768,1024),(1024,768),(1366,900)]:
  c=context(browser,w,h);p=c.new_page();errs=[];p.on("pageerror",lambda e:errs.append(str(e)))
  initial(p);p.get_by_role("button",name="Sacrament Meeting",exact=True).first.click()
  p.get_by_label("Title",exact=True).fill("Synthetic paper preview")
  p.get_by_role("button",name="Back",exact=True).click()
  p.evaluate("""async()=>{let db=await new Promise((ok,bad)=>{let r=indexedDB.open('ward-planner');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});await new Promise((ok,bad)=>{let tx=db.transaction('state','readwrite'),s=tx.objectStore('state'),r=s.get(1);r.onsuccess=()=>{let v=r.result,i=v.list.find(x=>x.title==='Synthetic paper preview');if(!i){bad(Error('fixture missing'));return}if(JSON.stringify(i.paperStyle)!==JSON.stringify({frame:7,mark:1,header:1,columns:0,typography:0})){bad(Error('new style missing: '+JSON.stringify(i.paperStyle)));return}i.ward='Sample Ward';i.stake='Example Stake';i.roles[0]='Sample role';let hymn=i.items.find(x=>x.k===2);hymn.num=['2','2','2'];hymn.text=['The Spirit of God','Espiritu ng Diyos','Ang Espiritu sa Dios'];hymn.notes='PRIVATE_NOTE_EXCLUDE';s.put(v)};tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}""")
  p.reload(wait_until="domcontentloaded");expect(p.locator("#root .hero")).to_be_visible()
  nav(p,"Programs");p.locator(".wp-entry").filter(has_text="Synthetic paper preview").locator(".wp-title").click()
  p.get_by_role("button",name="Preview & print",exact=True).or_(p.get_by_role("button",name="Preview",exact=True)).click()
  paper=p.locator(".preview-layout article[data-ward-handout]")
  expect(paper).to_be_visible();expect(paper.locator(".paper-church-name")).to_have_attribute("aria-label",church);expect(paper.locator(".paper-church-line")).to_have_count(3)
  expect(paper.locator(".paper-ward-name")).to_have_text("Sample Ward")
  p.screenshot(path=str(OUT/f"default-A-{w}.png"),full_page=True)
  expect(paper.locator("a.ward-hymn-link").first).to_be_visible();bounds(p,paper)
  p.locator(".preview-layout .preview-design").click()
  picker=p.locator(".preview-layout .ward-compact-picker");expect(picker).to_be_visible()
  expect(picker.locator(".paper-picker-grid button").filter(has_text="Reverent Classic")).to_have_attribute("aria-pressed","true")
  expect(picker.locator(".paper-picker-grid button")).to_have_count(6)
  layouts=["Reverent Classic","Modern Ward","Quiet Editorial","Compact Program","Program First"];types=["Classic Serif","Modern Sans","Editorial"]
  for header,name in enumerate(layouts,1):
   picker.get_by_role("tab",name="Header").click();picker.get_by_role("button",name=name,exact=False).click()
   expect(paper.locator(".paper-heading-"+str(header))).to_have_count(1)
   for typography,label in enumerate(types):
    picker.get_by_role("tab",name="Type").click();expect(picker.locator(".paper-picker-grid button")).to_have_count(3)
    picker.get_by_role("button",name=label,exact=False).click()
    expect(paper.locator(".paper-type-"+str(typography))).to_have_count(1);expect(paper.locator(".paper-church-line")).to_have_count(3);bounds(p,paper)
    if typography==1:expect(paper.locator(".paper-church-line.line-2")).to_have_css("font-weight","700")
    else:assert "Lora" in paper.locator(".paper-church-line.line-2").evaluate("(e)=>getComputedStyle(e).fontFamily")
    if w in [390,1024] and header in [4,5] and typography==0:p.screenshot(path=str(OUT/f"layout-{header}-type-{typography}-{w}.png"),full_page=True)
  p.screenshot(path=str(OUT/f"typography-picker-{w}.png"),full_page=True)
  picker.get_by_role("tab",name="Header").click();picker.get_by_role("button",name="Modern Ward",exact=True).click()
  picker.get_by_role("tab",name="Type").click();picker.get_by_role("button",name="Classic Serif",exact=False).click()
  expect(paper.locator(".paper-heading-2")).to_have_count(1)
  picker.get_by_role("tab",name="Border").click();expect(picker.locator(".paper-picker-grid button")).to_have_count(12)
  p.screenshot(path=str(OUT/f"picker-{w}.png"),full_page=True)
  if w==1024:
   p.evaluate("document.documentElement.setAttribute('data-ward-theme','dark')")
   expect(paper.locator(".paper-heading")).to_have_css("background-color","rgb(255, 254, 250)")
   expect(paper.locator(".paper-actual-title")).to_have_css("color","rgb(23, 54, 81)")
   expect(picker.locator(".paper-picker-grid button").first).to_have_css("background-color","rgb(246, 250, 249)")
   expect(picker.locator(".paper-picker-grid button").first).to_have_css("color","rgb(23, 54, 81)")
   expect(picker.get_by_role("tab",name="Border")).to_have_css("color","rgb(23, 54, 81)")
   p.screenshot(path=str(OUT/"picker-dark-tablet-landscape.png"),full_page=True)
   p.evaluate("document.documentElement.removeAttribute('data-ward-theme')")
  for frame in ["Heritage steps","Chapel arch","Gold ribbon","Living water","Woven corners"]:
   picker.get_by_role("button",name=frame,exact=False).click();bounds(p,paper)
  picker.get_by_role("tab",name="Icon").click();expect(picker.locator(".paper-picker-grid button")).to_have_count(12)
  for mark in ["Chapel outline","Candle","Wheat sprig","Music note","Peace dove"]:picker.get_by_role("button",name=mark,exact=False).click()
  picker.get_by_role("tab",name="Columns").click();picker.get_by_role("button",name="Two columns",exact=True).click()
  expect(paper.locator(".ward-paper-body")).to_have_attribute("data-paper-columns","2")
  p.locator(".preview-layout .preview-design").click()
  p.screenshot(path=str(OUT/f"local-{w}.png"),full_page=True)
  # exact new payload from the real share action, never send publicly.
  p.locator(".preview-layout .preview-share").click()
  pdfbutton=p.locator("dialog.share").get_by_role("button",name="PDF",exact=True)
  expect(pdfbutton).to_be_enabled(timeout=30000)
  with p.expect_download() as dl:pdfbutton.click()
  downloaded=dl.value;downloaded.save_as(str(OUT/f"share-download-{w}.pdf"))
  pdftext=subprocess.run(["pdftotext",str(OUT/f"share-download-{w}.pdf"),"-"],check=True,capture_output=True,text=True).stdout
  assert "Sample Ward" in pdftext and all(line.casefold() in " ".join(pdftext.split()).casefold() for line in ["The Church of","Jesus Christ","of Latter-day Saints"]) and "PRIVATE_NOTE_EXCLUDE" not in pdftext,pdftext
  # Font metrics are not equal across serif/sans; actual PDF word boxes must not overlap.
  bbox=subprocess.run(["pdftotext","-bbox",str(OUT/f"share-download-{w}.pdf"),"-"],check=True,capture_output=True,text=True).stdout
  words=[e for e in ET.fromstring(bbox).iter() if e.tag.endswith("word")]
  def box_for(word,after=0):return next(e for k,e in enumerate(words) if k>=after and (e.text or "").casefold()==word.casefold())
  upper=box_for("CHURCH");middle=box_for("JESUS");last=box_for("SAINTS");ward=box_for("Sample")
  assert float(middle.attrib["yMin"])>=float(upper.attrib["yMax"])+1,(upper.attrib,middle.attrib)
  assert float(ward.attrib["yMin"])>=float(last.attrib["yMax"])+.5,(last.attrib,ward.attrib)
  p.get_by_role("button",name="Copy link",exact=True).click()
  p.wait_for_function("async()=>((await navigator.clipboard.readText()).includes('#program-v1='))",timeout=30000)
  actual=p.evaluate("navigator.clipboard.readText()");data=json.loads(gzip.decompress(base64.urlsafe_b64decode(actual.split("#program-v1=")[1]+"===")))
  assert data["paperStyle"]=={"frame":11,"mark":11,"header":2,"columns":2,"typography":0},data["paperStyle"]
  assert data["paperInfo"]["ward"]=="Sample Ward" and "PRIVATE_NOTE_EXCLUDE" not in json.dumps(data)
  p.goto("about:blank");p.goto(actual);a=p.locator("#root article.sharedPaper")
  expect(a.locator(".paper-ward-name")).to_have_text("Sample Ward");expect(a.locator("a.ward-hymn-link").first).to_be_visible()
  # Old and new share links still render, exact full text and layout.
  a=open_shared(p,old);expect(a.locator("h2")).to_have_text("Legacy program");expect(a.locator(".paper-heading")).to_have_count(0);bounds(p,a)
  a=open_shared(p,short);expect(a.locator(".paper-church-name")).to_have_attribute("aria-label",church);expect(a.locator(".paper-church-line")).to_have_count(3);expect(a.locator(".ward-paper-body")).to_have_attribute("data-paper-columns","1");bounds(p,a)
  p.screenshot(path=str(OUT/f"shared-short-{w}.png"),full_page=True)
  long_variant={**long,"paperStyle":{**long["paperStyle"],"header":4 if w in (390,1024) else 5,"typography":(0 if w==390 else 1 if w==768 else 2)}}
  a=open_shared(p,long_variant);expect(a.locator(".ward-paper-body")).to_have_attribute("data-paper-columns","2");expect(a.locator(".ward-paper-item")).to_have_count(60);bounds(p,a)
  if w==768:p.evaluate("document.documentElement.setAttribute('data-ward-theme','dark')")
  p.get_by_role("button",name="Fullscreen handout",exact=True).click();dialog=p.locator("dialog.ward-fullscreen-handout");expect(dialog).to_be_visible()
  p.wait_for_function("""()=>{let d=document.querySelector('.ward-fullscreen-handout'),s=d?.querySelector('.ward-fullscreen-stage'),a=d?.querySelector('article');if(!s||!a)return false;let r=a.getBoundingClientRect(),v=s.getBoundingClientRect();return r.width<=v.width+1&&r.height<=v.height+1&&r.left>=v.left-1&&r.right<=v.right+1&&r.top>=v.top-1&&r.bottom<=v.bottom+1}""")
  expect(dialog.locator(".ward-paper-item")).to_have_count(60)
  p.screenshot(path=str(OUT/f"shared-long-fit-{w}.png"));dialog.get_by_role("button",name="Close",exact=True).click()
  pages=pdfcheck(p,f"long-print-{w}.pdf",60)
  if w==390:print("Long PDF pages",pages)
  assert not errs,errs
  c.close();print("PASS",w,h,"defaults, 12 options each, picker, shared, full-page fit, PDF all 60 items",flush=True)
 browser.close();server.shutdown()
