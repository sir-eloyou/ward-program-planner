import json,pathlib,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent;OUT=R/'proof';meta=json.loads((OUT/'actions-proof.json').read_text());state={'base':False}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(R/('base/candidate' if state['base'] else 'candidate')),**kw)
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','totalDownloads':343,'checkedAt':'2026-12-30T00:50:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8888),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8888'
def new(browser,w,h,dark=False,base=False):
 state['base']=base;c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block',reduced_motion='reduce')
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort())
 p=c.new_page();p.goto(origin);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
 expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',meta['base'] if base else meta['revision'])
 expect(p.locator('#ward-android-release-banner .ward-release-version')).to_have_text('v0.2.15')
 p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click()
 expect(p.locator('.ward-editor-columns')).to_be_visible();p.get_by_label('Title',exact=True).fill('Sample sacrament meeting');p.get_by_label('Title',exact=True).press('Tab');p.evaluate('window.scrollTo(0,0)')
 if dark:p.evaluate("window.wardAppearance.set('dark')");expect(p.locator('html')).to_have_attribute('data-ward-theme','dark')
 return c,p
def controls(p):
 return p.locator('#root main.wrap:has(>.ward-editor-columns)>.bar.heading.controls')
def geometry(p):
 h=controls(p);b=h.get_by_role('button',name='Back',exact=True);s=h.get_by_role('button',name='Share',exact=True);c=h.get_by_role('button',name='Conduct',exact=True);return [x.bounding_box() for x in [b,s,c]]
def verify_mobile(p,w,h):
 t=controls(p);s=t.get_by_role('button',name='Share',exact=True);c=t.get_by_role('button',name='Conduct',exact=True);b,sb,cb=geometry(p);assert abs(sb['y']-cb['y'])<=1 and abs(sb['height']-cb['height'])<=1 and abs(sb['width']-cb['width'])<=1,(w,b,sb,cb)
 assert sb['height']>=48 and sb['width']>=100 and cb['width']>=100 and sb['x']+sb['width']+5<=cb['x'] and b['y']+b['height']<=sb['y']+1,(w,b,sb,cb)
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
 for x in [s,c]:
  expect(x.locator('svg')).to_be_visible();assert x.evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
 assert c.evaluate("(el)=>el.classList.contains('primary')")
 bar=p.locator('.ward-mobile-editor-tabs');expect(bar).to_be_visible();r=bar.bounding_box();assert cb['y']+cb['height']<r['y'] and 55<=r['height']<=100
 expect(p.locator('.ward-desktop-preview')).to_be_hidden()
def actions(p,w):
 t=controls(p);t.get_by_role('button',name='Share',exact=True).click();d=p.locator('dialog.share');expect(d).to_be_visible();expect(d.get_by_role('button',name='PDF',exact=True)).to_be_enabled(timeout=20000);d.get_by_role('button',name='Close',exact=True).click();expect(d).to_have_count(0)
 t.get_by_role('button',name='Conduct',exact=True).click();expect(p.locator('.live')).to_be_visible();p.locator('.live').get_by_role('button',name='Edit',exact=True).click();expect(p.locator('.ward-editor-columns')).to_be_visible();expect(p.get_by_label('Title',exact=True)).to_have_value('Sample sacrament meeting')
 if w<680:p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click()
 else:p.locator('.ward-desktop-preview').click()
 expect(p.locator('.preview-layout article[data-ward-handout]')).to_be_visible()
 p.get_by_role('button',name='Fullscreen handout',exact=True).click();expect(p.locator('dialog.ward-fullscreen-handout')).to_be_visible();p.get_by_role('button',name='Close',exact=True).click();expect(p.locator('dialog.ward-fullscreen-handout')).to_have_count(0)
 p.get_by_role('button',name='Back',exact=True).click();expect(p.get_by_label('Title',exact=True)).to_have_value('Sample sacrament meeting')
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for w,h in [(320,760),(390,844),(550,950),(679,1000),(768,1024),(1366,900)]:
  if w>=680:
   c,p=new(browser,w,h,base=True);g0=geometry(p);c.close()
  c,p=new(browser,w,h);errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
  if w<680:verify_mobile(p,w,h)
  else:
   assert geometry(p)==g0,(w,geometry(p),g0);expect(p.locator('.ward-mobile-editor-tabs')).to_be_hidden();expect(p.locator('.ward-desktop-preview')).to_be_visible()
  p.screenshot(path=str(OUT/f'actions-light-{w}.png'))
  if w<680:
   p.evaluate("window.wardAppearance.set('dark')");expect(p.locator('html')).to_have_attribute('data-ward-theme','dark');verify_mobile(p,w,h);p.screenshot(path=str(OUT/f'actions-dark-{w}.png'))
  actions(p,w);assert not errs,errs;c.close();print('PASS',w,h,'layout, Share dialog, Conduct and preview/fullscreen',flush=True)
 browser.close()
server.shutdown()
