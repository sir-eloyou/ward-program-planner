import json,pathlib,threading,urllib.parse,time,re,subprocess
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path.cwd()/'ward-central-bikol-review';P=R/'public'; OUT=R/'evidence'; OUT.mkdir(exist_ok=True)
state={'mode':'before','version':'ward-refresh-20261228-6','posts':{},'nav':0}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(P),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache, max-age=0, must-revalidate');super().end_headers()
 def data(self,code,b,m):
  self.send_response(code);self.send_header('Content-Type',m);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_GET(self):
  u=urllib.parse.urlparse(self.path)
  if u.path=='/api/apk-download-count':return self.data(200,json.dumps({'status':'ok','counts':[{'tag':'v0.2.11-rn-preview.1','downloads':3},{'tag':'v0.2.8-rn-preview.1','downloads':7}]}).encode(),'application/json')
  if u.path in ['/api/program','/.netlify/functions/program']:
   key=urllib.parse.parse_qs(u.query).get('id',[''])[0];b=state['posts'].get(key);return self.data(200 if b else 404,b or b'','application/octet-stream')
  if u.path=='/ward-release.json':return self.data(200,json.dumps({'revision':state['version']}).encode(),'application/json')
  if u.path in ['/','/index.html']:
   state['nav']+=1
   if state['mode']!='new':return self.data(200,(R/('before-index.html' if state['mode']=='legacy' else state['mode']+'-index.html')).read_bytes(),'text/html')
  if u.path=='/sw.js' and state['mode']!='new':
   b=(R/('before-sw.js' if state['mode']=='legacy' else state['mode']+'-sw.js')).read_text()
   if state['mode']=='legacy':
    # Simulate an older cache-first worker, not claimed as a recovered legacy version.
    b=b[:b.index('self.onfetch=')]+"""self.onfetch=e=>{if(e.request.method==='GET'&&new URL(e.request.url).origin===self.location.origin)e.respondWith(caches.open(version).then(c=>c.match(e.request)).then(r=>r||fetch(e.request)))}"""
   return self.data(200,b.encode(),'application/javascript')
  return super().do_GET()
 def do_POST(self):
  u=urllib.parse.urlparse(self.path);key=urllib.parse.parse_qs(u.query).get('id',[''])[0]
  if u.path not in ['/api/program','/.netlify/functions/program'] or not re.fullmatch('[a-f0-9]{64}',key):return self.data(400,b'','text/plain')
  state['posts'][key]=self.rfile.read(int(self.headers['Content-Length']));return self.data(201,b'','text/plain')
s=ThreadingHTTPServer(('127.0.0.1',8799),H);threading.Thread(target=s.serve_forever,daemon=True).start();O='http://127.0.0.1:8799'
def got(p):
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':
  b=p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True);expect(b).to_be_visible(timeout=20000);b.click()
def ready(p):
 expect(p.locator('#android-download')).to_be_visible(timeout=25000);got(p)
def controlled(p,cache):
 p.wait_for_function("(async()=>{const r=await navigator.serviceWorker.getRegistration();return r?.active?.state==='activated'&&!r.installing&&!r.waiting&&navigator.serviceWorker.controller===r.active&&(await caches.keys()).includes("+json.dumps(cache)+")})()",timeout=30000)
def latest(p):
 expect(p.locator('meta[name=ward-release]')).to_have_attribute('content','ward-refresh-20261228-6')
 expect(p.locator('#android-download a.apk-download')).to_have_attribute('href',re.compile('v0.2.11-rn-preview.1'))
def btn(p,n):return p.get_by_role('button',name=n,exact=True).first
results=[]
with sync_playwright() as pw:
 for engine,width,height in [('chromium',320,760),('chromium',390,844),('chromium',768,1024),('chromium',1366,900),('webkit',390,844),('webkit',768,1024)]:
  try:browser=(pw.chromium.launch(args=['--no-sandbox']) if engine=='chromium' else pw.webkit.launch())
  except Exception as ex:
   raise RuntimeError(f'Browser unavailable: {engine}') from ex
  ctx=browser.new_context(viewport={'width':width,'height':height},service_workers='allow',accept_downloads=True)
  state['mode']='before';state['version']='ward-refresh-20261228-5'
  p=ctx.new_page();p.goto(O);ready(p);controlled(p,'ward-refresh-20261228-5')
  p.locator('#android-download').scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{width}-before.png'))
  btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA preserved meeting');p.get_by_label(re.compile('Attendance \\(actual headcount\\)')).fill('17')
  btn(p,'Back').click();expect(p.get_by_role('button',name='QA preserved meeting Draft',exact=True).first).to_be_visible()
  # Open second old tab with an actively edited title; ordinary refresh only in first tab.
  old=ctx.new_page();old.goto(O);ready(old);btn(old,'Sacrament Meeting').click();old.get_by_label('Title',exact=True).fill('QA open editor still here')
  state['mode']='new';state['version']='ward-refresh-20261228-6';p.reload(wait_until='domcontentloaded');ready(p);latest(p);controlled(p,'ward-refresh-20261228-6')
  expect(p.get_by_role('button',name='QA preserved meeting Draft',exact=True).first).to_be_visible()
  expect(p.locator('.wp-entry').filter(has_text='QA preserved meeting').locator('.wp-attendance-number')).to_have_text('17')
  expect(old.get_by_label('Title',exact=True)).to_have_value('QA open editor still here')
  assert not p.locator('#ward-update-notice').count()
  p.locator('#android-download').scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{width}-after.png'))
  # A simulated subsequent deployment advertises a distinct revision; no navigation or auto-reload.
  btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA unsaved open editor')
  state['version']='ward-refresh-future-1';navs=state['nav']
  p.evaluate("window.dispatchEvent(new Event('online'))")
  expect(p.locator('#ward-update-notice')).to_be_visible(timeout=20000)
  p.screenshot(path=str(OUT/f'{engine}-{width}-notice.png'))
  p.wait_for_timeout(1500);assert state['nav']==navs
  expect(p.get_by_label('Title',exact=True)).to_have_value('QA unsaved open editor')
  p.once('dialog',lambda d:d.dismiss());p.locator('#ward-update-notice button').click()
  expect(p.get_by_label('Title',exact=True)).to_have_value('QA unsaved open editor')
  assert state['nav']==navs
  state['version']='ward-refresh-20261228-6'
  p.evaluate("window.dispatchEvent(new Event('online'))");expect(p.locator('#ward-update-notice')).to_have_count(0)
  btn(p,'Back').click();old.close()
  ctx.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p);latest(p)
  expect(p.get_by_role('button',name='QA preserved meeting Draft',exact=True).first).to_be_visible()
  assert not p.locator('#ward-update-notice').count()
  expect(p.locator('.wp-entry').filter(has_text='QA preserved meeting').locator('.wp-attendance-number')).to_have_text('17')
  ctx.set_offline(False)
  if engine=='chromium' and width==390:
   ctx.grant_permissions(['clipboard-read','clipboard-write'])
   btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA post-refresh share')
   btn(p,'Share').click();expect(p.locator('dialog.share')).to_be_visible()
   with p.expect_download(timeout=20000) as download:btn(p,'PDF').click()
   pdf=OUT/'post-refresh-share.pdf';download.value.save_as(str(pdf))
   assert 'QA post-refresh share' in subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
   btn(p,'Copy link').click();p.wait_for_function("document.querySelector('dialog.share [role=status]')?.innerText.includes('Copied')")
   shared=p.evaluate('navigator.clipboard.readText()');assert re.fullmatch(re.escape(O)+r'/#s[A-Za-z0-9_-]{22}',shared)
   recipient=ctx.new_page();recipient.goto(shared);expect(recipient.locator('article.sharedPaper')).to_be_visible(timeout=25000);got(recipient)
   expect(recipient.locator('article.sharedPaper')).to_contain_text('QA post-refresh share')
   recipient.close();results.append({'postRefreshShare':'Actual PDF and encrypted synthetic recipient pass'})
  ctx.close();browser.close()
  results.append({'engine':engine,'width':width,'normalRefresh':'new release + saved draft + open second tab unchanged','notice':'true newer only, cancel leaves editor intact','offline':'new version and saved program preserved'})
  print('PASS',results[-1],flush=True)
 # Legacy cache-first simulation: updated worker installs automatically on normal reload, but old HTML may have been served first.
 browser=pw.chromium.launch(args=['--no-sandbox'])
 c=browser.new_context(viewport={'width':390,'height':844},service_workers='allow')
 state['mode']='legacy';p=c.new_page();p.goto(O);ready(p);controlled(p,'ward-refresh-20261228-5')
 btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA legacy preserved draft');btn(p,'Back').click();expect(p.get_by_role('button',name='QA legacy preserved draft Draft',exact=True)).to_be_visible()
 state['mode']='new';p.reload(wait_until='domcontentloaded');ready(p)
 first=p.locator('meta[name=ward-release]').get_attribute('content')=='ward-refresh-20261228-6'
 # An old cache-first shell can remain on screen. Explicitly await its replacement worker, never reload the user automatically.
 p.evaluate('navigator.serviceWorker.getRegistration().then(r=>r.update()).catch(()=>{})')
 controlled(p,'ward-refresh-20261228-6')
 if not first:p.reload(wait_until='domcontentloaded');ready(p)
 second=p.locator('meta[name=ward-release]').get_attribute('content')=='ward-refresh-20261228-6'
 # Observed cache-first browser may continue returning old HTML on second reload. No promise for legacy; close and reopen while preserving saved records.
 if not second:
  p.close();p=c.new_page();p.goto(O,wait_until='domcontentloaded');ready(p)
 latest(p);expect(p.get_by_role('button',name='QA legacy preserved draft Draft',exact=True)).to_be_visible()
 results.append({'legacyCacheFirstSimulation':'first refresh latest' if first else ('second refresh required' if second else 'close old tab and reopen required; preserved saved draft')})
 print('LEGACY',results[-1],flush=True);c.close();browser.close()
(R/'evidence/result.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2));s.shutdown()
