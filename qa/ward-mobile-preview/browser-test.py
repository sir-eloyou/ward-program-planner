import base64,gzip,json,pathlib,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent; OUT=R/'proof';OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(R/'candidate'),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header("Cache-Control","no-cache");super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','totalDownloads':331,'checkedAt':'2026-12-30T00:20:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8879),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8879'
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def bounds(p):assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),p.viewport_size
def start(p):
 p.goto(origin);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
 expect(p.locator('#ward-android-release-banner')).to_be_visible()
 p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click()
 expect(p.locator('.ward-editor-columns')).to_be_visible()
 p.get_by_label('Title',exact=True).fill('Sample sacrament meeting')
 p.locator('.attendance-field input').fill('23')
def paper(p):return p.locator('.preview-layout article[data-ward-handout]')
def checkPreview(p):
 expect(paper(p)).to_be_visible();expect(p.locator('.preview-mode-tabs').get_by_role('button',name='Handout',exact=True)).to_have_attribute('aria-pressed','true')
 expect(paper(p)).to_contain_text('Sample sacrament meeting')
 expect(paper(p).locator('.paper-church-name')).to_be_visible()
 for mode in ['Script','Agenda','Handout']:p.locator('.preview-mode-tabs').get_by_role('button',name=mode,exact=True).click()
 expect(paper(p)).to_be_visible();bounds(p)
 p.get_by_role('button',name='Fullscreen handout',exact=True).click()
 expect(p.locator('dialog.ward-fullscreen-handout')).to_be_visible();p.get_by_role('button',name='Zoom in').click();expect(p.locator('.ward-fullscreen-zoom-level')).to_have_text('125%')
 p.get_by_role('button',name='Close',exact=True).click();expect(p.locator('dialog.ward-fullscreen-handout')).to_have_count(0)
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for w,h in [(320,760),(390,844),(430,932),(768,1024),(1366,900)]:
  c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block',reduced_motion='reduce');c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  start(p);bar=p.locator('.ward-mobile-editor-tabs')
  if w<680:
   expect(bar).to_be_visible();expect(bar.get_by_role('button',name='Edit',exact=True)).to_have_attribute('aria-pressed','true')
   expect(p.locator('.ward-editor-columns>aside')).to_be_hidden();expect(p.locator('.ward-desktop-preview')).to_be_hidden()
   r=bar.bounding_box();assert r['y']+r['height']>=h-1 and 55<=r['height']<=100,r
   bounds(p);p.screenshot(path=str(OUT/f'edit-{w}.png'))
   d=p.locator('.programItem').first;d.locator('summary').first.evaluate('(el)=>el.scrollIntoView({block:"center"})');d.locator('summary').first.click();expect(d).to_have_attribute('open','')
   p.evaluate('window.scrollTo(0,document.querySelector(".programItem").getBoundingClientRect().top+scrollY-80)')
   scroll=p.evaluate('scrollY')
   bar.get_by_role('button',name='Preview',exact=True).click();expect(bar.get_by_role('button',name='Preview',exact=True)).to_have_attribute('aria-pressed','true')
   expect(p.locator('.ward-editor-columns')).to_have_count(0);checkPreview(p)
   p.screenshot(path=str(OUT/f'preview-{w}.png'))
   p.evaluate("window.wardAppearance.set('dark')");expect(p.locator('html')).to_have_attribute('data-ward-theme','dark');p.screenshot(path=str(OUT/f'preview-dark-{w}.png'));p.evaluate("window.wardAppearance.set('light')")
   bar.get_by_role('button',name='Edit',exact=True).click();expect(p.locator('.ward-editor-columns')).to_be_visible();expect(p.get_by_label('Title',exact=True)).to_have_value('Sample sacrament meeting');expect(p.locator('.attendance-field input')).to_have_value('23')
   expect(d).to_have_attribute('open','');p.wait_for_function('(v)=>Math.abs(scrollY-v)<12',arg=scroll)
   bar.get_by_role('button',name='Preview',exact=True).click();p.get_by_role('button',name='Back',exact=True).click();expect(p.locator('.ward-editor-columns')).to_be_visible()
   expect(p.get_by_label('Title',exact=True)).to_have_value('Sample sacrament meeting')
  else:
   expect(bar).to_be_hidden();expect(p.locator('.ward-editor-columns>aside')).to_be_visible();expect(p.locator('.ward-desktop-preview')).to_be_visible()
   bounds(p);p.screenshot(path=str(OUT/f'edit-{w}.png'));p.locator('.ward-desktop-preview').click();checkPreview(p);p.screenshot(path=str(OUT/f'preview-{w}.png'));p.get_by_role('button',name='Back',exact=True).click()
  p.get_by_role('button',name='Back',exact=True).click();expect(p.locator('.wp-entry').filter(has_text='Sample sacrament meeting')).to_have_count(1);expect(bar).to_have_count(0)
  p.reload();expect(p.locator('#root .hero')).to_be_visible();nav(p,'Programs');p.locator('.wp-entry').filter(has_text='Sample sacrament meeting').locator('.wp-title').click();expect(p.locator('.attendance-field input')).to_have_value('23')
  doc={'l':0,'title':'Sample shared handout','meta':'Example Ward','script':False,'paperStyle':{'frame':7,'mark':1,'header':1,'columns':0},'rows':[['Opening hymn','#2 · The Spirit of God']]}
  code=base64.urlsafe_b64encode(gzip.compress(json.dumps(doc).encode())).decode().rstrip('=')
  p.goto(origin+'/#program-v1='+code);expect(p.locator('article.sharedPaper')).to_be_visible();expect(bar).to_have_count(0);expect(p.locator('a.ward-hymn-link')).to_have_attribute('href','https://www.churchofjesuschrist.org/study/manual/hymns/the-spirit-of-god?lang=eng')
  assert not errors,errors;c.close();print('PASS',w,h,'editor and bottom preview navigation, saved data, scroll and shared regressions',flush=True)
 browser.close()
server.shutdown()
