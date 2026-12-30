import json,pathlib,threading,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent; old=json.loads((R/'base/candidate/ward-release.json').read_text())['revision'];new=json.loads((R/'candidate/ward-release.json').read_text())['revision'];state={'new':False};proof=json.loads((R/'release-proof.json').read_text());floor=proof['count']['totalDownloads'];OUT=R/'proof';OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('candidate' if state['new'] else 'base/candidate')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':floor+1 if state['new'] else 350,'checkedAt':'2026-12-30T01:10:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8891),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8891'
def ready(p,rev):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000);expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',rev)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def worker(p,rev):
 # Do not rely on cache creation: actual active worker must respond with this version's cached shell.
 for attempt in range(6):
  p.evaluate('''async()=>{const r=await navigator.serviceWorker.getRegistration();if(r)await r.update()}''')
  p.wait_for_function('''async rev=>{const reg=await navigator.serviceWorker.getRegistration();if(!reg?.active||reg.installing||reg.waiting||!navigator.serviceWorker.controller||reg.active.state!=="activated")return false;const c=await caches.open(rev),r=await c.match('/index.html');return r&&(await r.text()).includes(rev)}''',arg=rev,timeout=45000)
  p.context.set_offline(True)
  try:actual=p.evaluate('''async()=>{try{return await (await fetch('/index.html')).text()}catch{return ''}}''')
  finally:p.context.set_offline(False)
  if rev in actual:break
  p.wait_for_timeout(1000)
 else:raise AssertionError('Exact active service worker did not serve revision offline: '+rev)
 print('active worker independently served offline',rev,flush=True)
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def banner(p,offline=False):
 v='v0.2.16' if state['new'] else 'v0.2.15'
 b=p.locator('#ward-android-release-banner');expect(b.locator('.ward-release-version')).to_have_text(v);expect(b.locator('.ward-release-download')).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/download/'+v+'-rn-preview.1/Ward-Planner-'+v+'.apk')
 expect(p.locator('#android-download [data-apk-download-count] strong')).to_contain_text(str(floor+1 if state['new'] else 350)+' total downloads'+(' (last known)' if offline else ''))
 if state['new']:expect(b.locator('.ward-release-description')).to_have_text('New handout designs, typography, borders and icons.')
 if offline:expect(b.locator('.ward-release-offline')).to_have_text('Offline · Last known release')
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  state['new']=False;c=browser.new_context(viewport={'width':w,'height':h},service_workers='allow',reduced_motion='reduce')
  c.route(re.compile(r'^https?://(?!127\.0\.0\.1:8891(?:/|$))'),lambda r:r.abort())
  p=c.new_page();p.goto(origin);ready(p,old);p.wait_for_function('!!navigator.serviceWorker.controller',timeout=30000);worker(p,old);banner(p)
  p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();p.get_by_label('Title',exact=True).fill('Synthetic retained program');p.locator('.attendance-field input').fill('23');p.get_by_role('button',name='Back',exact=True).click();nav(p,'Home')
  state['new']=True;p.reload(wait_until='domcontentloaded');ready(p,new);banner(p);worker(p,new)
  # With the exact active worker verified, offline open must use new shell and local program.
  c.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p,new);banner(p,True)
  nav(p,'Programs');entry=p.locator('.wp-entry').filter(has_text='Synthetic retained program');expect(entry).to_have_count(1);entry.locator('.wp-title').click();expect(p.get_by_label('Title',exact=True)).to_have_value('Synthetic retained program');expect(p.locator('.attendance-field input')).to_have_value('23')
  if w<680:
   b=p.locator('.bar.heading.controls>.buttons');s=b.get_by_role('button',name='Share',exact=True).bounding_box();d=b.get_by_role('button',name='Conduct',exact=True).bounding_box();assert abs(s['y']-d['y'])<=1
   p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click()
  else:p.locator('.ward-desktop-preview').click()
  p.locator('.preview-mode-tabs').get_by_role('button',name='Script',exact=True).click();trigger=p.locator('.ward-script-fullscreen-trigger');expect(trigger).to_be_visible();trigger.click();expect(p.locator('dialog.ward-script-reader')).to_contain_text('Synthetic retained program');p.keyboard.press('Escape');expect(p.locator('dialog.ward-script-reader')).to_have_count(0)
  p.locator('.preview-mode-tabs').get_by_role('button',name='Handout',exact=True).click()
  paper=p.locator('.preview-layout article[data-ward-handout]')
  expect(paper.locator('.paper-church-name')).to_have_attribute('aria-label','The Church of Jesus Christ of Latter-day Saints')
  expect(paper.locator('.paper-church-line')).to_have_count(3)
  p.locator('.preview-layout .preview-design').click();picker=p.locator('.preview-layout .ward-compact-picker')
  picker.get_by_role('tab',name='Header').click();picker.get_by_role('button',name='Program First',exact=False).click()
  picker.get_by_role('tab',name='Type').click();picker.get_by_role('button',name='Editorial',exact=False).click()
  expect(paper.locator('.paper-heading-5.paper-type-2')).to_have_count(1)
  p.locator('.preview-layout .preview-design').click()
  p.locator('.preview-layout .preview-share').click()
  pdf=p.locator('dialog.share').get_by_role('button',name='PDF',exact=True);expect(pdf).to_be_enabled(timeout=30000)
  with p.expect_download(timeout=30000) as dl:pdf.click()
  dl.value.save_as(str(OUT/f'offline-paper-{w}.pdf'))
  p.get_by_role('button',name='Close',exact=True).click()
  c.close();print('PASS',w,h,'exact current→next active SW, .16 metadata, offline saved data, Script + compact actions + new paper and PDF',flush=True)
 browser.close()
server.shutdown()
