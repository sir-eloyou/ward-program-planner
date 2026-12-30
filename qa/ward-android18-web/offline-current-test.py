import json,pathlib,threading,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent; old=json.loads((R/'base/candidate/ward-release.json').read_text())['revision'];new=json.loads((R/'candidate/ward-release.json').read_text())['revision'];state={'new':False}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('candidate' if state['new'] else 'base/candidate')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':362,'checkedAt':'2026-12-30T01:30:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8891),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8891'
def ready(p,rev):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000);expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',rev)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def worker(p,rev):
 # Do not rely on cache creation: actual active worker must respond with this version's cached shell.
 p.evaluate('''async()=>{const r=await navigator.serviceWorker.getRegistration();if(r)await r.update()}''')
 p.wait_for_function('''async rev=>{const reg=await navigator.serviceWorker.getRegistration();if(!reg?.active||reg.installing||reg.waiting||!navigator.serviceWorker.controller||reg.active.state!=="activated")return false;const r=await fetch('/index.html');return (await r.text()).includes('name="ward-release" content="'+rev+'"')}''',arg=rev,timeout=45000)
 print('active worker',rev,p.evaluate('''async()=>{const r=await navigator.serviceWorker.getRegistration();return [r.active.state,!!navigator.serviceWorker.controller,await caches.keys()]}'''),flush=True)
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def banner(p,offline=False,new=False):
 b=p.locator('#ward-android-release-banner');version='v0.2.18' if new else 'v0.2.16';expect(b.locator('.ward-release-version')).to_have_text(version);expect(b.locator('.ward-release-download')).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/download/'+version+'-rn-preview.1/Ward-Planner-'+version+'.apk');
 if new:expect(b.locator('.ward-release-description')).to_contain_text('Simpler Script and Program tabs')
 expect(p.locator('#android-download [data-apk-download-count] strong')).to_contain_text('362 total downloads'+(' (last known)' if offline else ''))
 if offline:expect(b.locator('.ward-release-offline')).to_have_text('Offline · Last known release')
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  state['new']=False;c=browser.new_context(viewport={'width':w,'height':h},service_workers='allow',reduced_motion='reduce')
  c.route(re.compile(r'^https?://(?!127\.0\.0\.1:8891(?:/|$))'),lambda r:r.abort())
  p=c.new_page();p.goto(origin);ready(p,old);p.wait_for_function('!!navigator.serviceWorker.controller',timeout=30000);worker(p,old);banner(p)
  p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();p.get_by_label('Title',exact=True).fill('Synthetic retained program');p.locator('.attendance-field input').fill('23');p.get_by_role('button',name='Back',exact=True).click();nav(p,'Home')
  state['new']=True;p.reload(wait_until='domcontentloaded');ready(p,new);banner(p,new=True);worker(p,new)
  # With the exact active worker verified, offline open must use new shell and local program.
  c.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p,new);banner(p,True,new=True)
  nav(p,'Programs');entry=p.locator('.wp-entry').filter(has_text='Synthetic retained program');expect(entry).to_have_count(1);entry.locator('.wp-title').click();expect(p.get_by_label('Title',exact=True)).to_have_value('Synthetic retained program');expect(p.locator('.attendance-field input')).to_have_value('23')
  if w<680:
   b=p.locator('.bar.heading.controls>.buttons');s=b.get_by_role('button',name='Share',exact=True).bounding_box();d=b.get_by_role('button',name='Conduct',exact=True).bounding_box();assert abs(s['y']-d['y'])<=1
   p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click()
  else:p.locator('.ward-desktop-preview').click()
  handout=p.locator('.preview-layout article[data-ward-handout]');expect(handout.locator('.paper-church-line.line-2')).to_be_visible();expect(handout.locator('.paper-heading')).to_be_visible();p.locator('.preview-layout .preview-share').click();d=p.locator('dialog.share');expect(d.get_by_role('button',name='PDF',exact=True)).to_be_enabled(timeout=30000);d.get_by_role('button',name='Close',exact=True).click();p.locator('.preview-mode-tabs').get_by_role('button',name='Script',exact=True).click();trigger=p.locator('.ward-script-fullscreen-trigger');expect(trigger).to_be_visible();trigger.click();expect(p.locator('dialog.ward-script-reader')).to_contain_text('Synthetic retained program');p.keyboard.press('Escape');expect(p.locator('dialog.ward-script-reader')).to_have_count(0)
  c.close();print('PASS',w,h,'exact latest active SW, .16 metadata, offline data, compact handout + PDF and script',flush=True)
 browser.close()
server.shutdown()
