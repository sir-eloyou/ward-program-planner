import json, pathlib, threading, urllib.parse, re, subprocess, time, hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
ROOT=pathlib.Path.cwd()/'ward-v026-download-link-only'
PUBLIC=ROOT/'public'; OUT=ROOT/'evidence';OUT.mkdir(exist_ok=True)
M=json.loads((ROOT/'manifest.json').read_text());TAG=M['release']['tag'];URL=M['release']['url'];ORIGIN='http://127.0.0.1:8798'
state={'old':False,'counter':'ok','programs':{},'counterRequests':0,'programPost':0}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(PUBLIC),**kw)
 def log_message(self,*a):pass
 def send_data(self,status,data,typ):
  self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-store');self.send_header('Content-Length',len(data));self.end_headers();self.wfile.write(data)
 def do_GET(self):
  u=urllib.parse.urlparse(self.path)
  if u.path=='/api/apk-download-count':
   state['counterRequests']+=1
   if state['counter']=='fail':return self.send_data(503,b'{"status":"unavailable","counts":[]}',"application/json")
   if state['counter']=='stale':return self.send_data(200,json.dumps({'status':'ok','counts':[{'tag':'v0.2.5-rn-preview.1','downloads':7}]}).encode(),'application/json')
   return self.send_data(200,json.dumps({'status':'ok','counts':[{'tag':TAG,'downloads':2},{'tag':'v0.2.5-rn-preview.1','downloads':7}]}).encode(),'application/json')
  if u.path in ['/api/program','/.netlify/functions/program']:
   key=urllib.parse.parse_qs(u.query).get('id',[''])[0]
   data=state['programs'].get(key)
   return self.send_data(200 if data else 404,data or b'','application/octet-stream')
  if u.path=='/__before' or (state['old'] and u.path in ['/','/index.html']):return self.send_data(200,(ROOT/'before-index.html').read_bytes(),'text/html')
  if state['old'] and u.path=='/sw.js':return self.send_data(200,(ROOT/'before-sw.js').read_bytes(),'application/javascript')
  super().do_GET()
 def do_POST(self):
  u=urllib.parse.urlparse(self.path)
  if u.path not in ['/api/program','/.netlify/functions/program']:return self.send_data(405,b'','text/plain')
  key=urllib.parse.parse_qs(u.query).get('id',[''])[0]
  if not re.fullmatch('[a-f0-9]{64}',key):return self.send_data(400,b'','text/plain')
  n=int(self.headers.get('Content-Length','0'));state['programs'][key]=self.rfile.read(n);state['programPost']+=1
  return self.send_data(201,b'','text/plain')
server=ThreadingHTTPServer(('127.0.0.1',8798),H);threading.Thread(target=server.serve_forever,daemon=True).start()
result={'scope':'isolated loopback browser fixture and immutable link-only patch','widths':{}}
def got(page):
 b=page.get_by_role('button',name='Got it',exact=True)
 if b.count():b.click()
def setup(c,route='/',allow_sw=False):
 page=c.new_page();errors=[];external=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 if not allow_sw:
  def block(r):
   if r.request.url.startswith(ORIGIN) or r.request.url.startswith('data:') or r.request.url.startswith('blob:'):r.continue_()
   else:external.append(r.request.url);r.abort()
  page.route('**/*',block)
 page.goto(ORIGIN+route,wait_until='domcontentloaded');expect(page.locator('#android-download')).to_be_visible(timeout=25000);got(page);return page,errors,external
def footer(page,tag):
 f=page.locator('#android-download');expect(f).to_be_visible()
 expect(f.locator('a.apk-download')).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/download/'+tag+'/Ward-Planner-React-Native.apk')
 expect(f.locator('[data-apk-download-count]')).not_to_contain_text('Checking')
 return f
def btn(page,n):return page.get_by_role('button',name=n,exact=True).first
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--no-sandbox'])
 for width,height in [(320,760),(390,844),(768,1024),(1366,900)]:
  for kind,tag in [('before','v0.2.5-rn-preview.1'),('after',TAG)]:
   c=browser.new_context(viewport={'width':width,'height':height},service_workers='block')
   page,e,ext=setup(c,'/__before' if kind=='before' else '/');f=footer(page,tag);link=f.locator('a.apk-download');f.scroll_into_view_if_needed()
   assert not e+ext,(kind,width,e,ext)
   expect(link).to_have_text('Download Android app');expect(f).to_contain_text('Back up first. Update without uninstalling.')
   expect(f.get_by_role('link',name='Release notes',exact=True)).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/tag/'+tag)
   expect(f.locator('[data-apk-download-count]')).to_contain_text('Includes repeats.')
   if kind=='after':
    expect(f).to_contain_text('v0.2.6 preview · 65.7 MB')
    for name in ['Previous v0.2.4','Previous React Native preview','Older React Native','Previous Flutter preview','Older Flutter']:
     assert f.get_by_role('link',name=name,exact=True).count()==0,(width,name)
    old=f.locator('a[href$="/v0.2.0-rn-preview.1"]');assert old.count()==1 and not old.is_visible()
    expect(f.locator('[data-apk-download-count]')).to_contain_text('2 downloads')
   else:expect(f.locator('[data-apk-download-count]')).to_contain_text('7 downloads')
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
   box=link.bounding_box();result['widths'].setdefault(str(width),{})[kind]=box
   f.screenshot(path=str(OUT/f'{kind}-{width}-footer.png'));page.screenshot(path=str(OUT/f'{kind}-{width}-page.png'))
   c.close()
  b,a=result['widths'][str(width)]['before'],result['widths'][str(width)]['after']
  assert all(abs(b[k]-a[k])<=1 for k in ['x','width','height']),(width,a,b)
 # Cached response missing latest release, and endpoint error: never attribute old downloads to new APK.
 for mode in ['stale','fail']:
  state['counter']=mode;c=browser.new_context(viewport={'width':390,'height':844},service_workers='block')
  page,e,ext=setup(c);f=footer(page,TAG)
  expect(f.locator('[data-apk-download-count]')).to_contain_text('Downloads unavailable')
  assert not e+ext
  c.close()
 state['counter']='ok';result['missingCurrentAndError']='unavailable, no bogus old count'
 # Actual conduct timer and share/PDF smoke with synthetic local program, no remote traffic.
 for mode in ['conduct','share']:
  c=browser.new_context(viewport={'width':390,'height':844},service_workers='block',accept_downloads=True)
  c.grant_permissions(['clipboard-read','clipboard-write']);page,e,ext=setup(c)
  btn(page,'Sacrament Meeting').click();page.get_by_label('Title',exact=True).fill('QA Link Patch')
  page.get_by_label('Meeting length (min)',exact=True).fill('60')
  if mode=='conduct':
   btn(page,'Conduct').click();timer=page.locator('.live .conductTimer');expect(timer).to_be_visible()
   before=timer.locator('.conductCountdown').inner_text();page.wait_for_timeout(2200);after=timer.locator('.conductCountdown').inner_text()
   assert before!=after,(before,after)
   btn(page,'Reset').click();expect(timer.locator('.conductRemainingLabel')).to_have_text('Remaining')
   btn(page,'Teleprompter').click();expect(page.locator('.prompter')).to_be_visible()
   page.screenshot(path=str(OUT/'conduct-regression.png'))
  else:
   btn(page,'Share').click();expect(page.locator('dialog.share')).to_be_visible();expect(btn(page,'PDF')).to_be_enabled(timeout=20000)
   with page.expect_download(timeout=20000) as download:btn(page,'PDF').click()
   pdf=OUT/'synthetic-share.pdf';download.value.save_as(str(pdf));assert 'QA Link Patch' in subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
   btn(page,'Copy link').click();page.wait_for_function("document.querySelector('dialog.share [role=status]')?.innerText.includes('Copied')")
   shared=page.evaluate('navigator.clipboard.readText()');assert re.match(ORIGIN+r'/#s[A-Za-z0-9_-]{22}$',shared)
   recipient=c.new_page();recipient.goto(shared,wait_until='domcontentloaded');expect(recipient.locator('article.sharedPaper')).to_be_visible(timeout=25000);got(recipient)
   expect(recipient.locator('article.sharedPaper')).to_contain_text('QA Link Patch')
   recipient.close();page.screenshot(path=str(OUT/'share-regression.png'))
  assert not e+ext,(mode,e,ext);c.close()
 result['conductAndShare']='actual timer tick/reset/teleprompter, PDF and encrypted local recipient PASS'
 result['shareFixturePosts']=state['programPost'];(OUT/'partial-result.json').write_text(json.dumps(result,indent=2))
 # Preserve an existing synthetic saved program and exercise actual SW replacement.
 state['old']=True
 c=browser.new_context(viewport={'width':390,'height':844},service_workers='allow')
 page,e,ext=setup(c,allow_sw=True);footer(page,'v0.2.5-rn-preview.1')
 page.wait_for_function("navigator.serviceWorker.ready.then(()=>caches.keys()).then(a=>a.includes('ward-conduct-review-5bd64115a652'))")
 btn(page,'Sacrament Meeting').click();page.get_by_label('Title',exact=True).fill('QA Saved Before Update')
 btn(page,'Back').click();expect(page.get_by_role('button',name=re.compile(r'^QA Saved Before Update(?: Draft)?).to_be_visible()
 state['old']=False
 page.evaluate('navigator.serviceWorker.getRegistration().then(r=>r.update())')
 page.wait_for_function("(async()=>!!(await navigator.serviceWorker.getRegistration()).waiting || (await caches.keys()).includes("+json.dumps(M['cacheVersion'])+"))()",timeout=30000)
 page.close()
 page=c.new_page();page.goto(ORIGIN,wait_until='domcontentloaded');expect(page.locator('#android-download')).to_be_visible(timeout=25000);got(page)
 page.wait_for_function("caches.keys().then(a=>a.includes("+json.dumps(M['cacheVersion'])+")&&!a.includes('ward-conduct-review-5bd64115a652'))",timeout=30000)
 expect(page.get_by_text('QA Saved Before Update',exact=True).first).to_be_visible();footer(page,TAG)
 c.set_offline(True);page.reload(wait_until='domcontentloaded');got(page)
 expect(page.get_by_text('QA Saved Before Update',exact=True).first).to_be_visible()
 expect(page.locator('#android-download a.apk-download')).to_have_attribute('href',URL)
 c.set_offline(False);c.close();browser.close()
 result['migration']='actual prior-cache→new-cache activation; local saved program retained; offline reload shows new APK'
 result['pass']=True
(OUT/'result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
server.shutdown()
)).first).to_be_visible()
 state['old']=False
 page.evaluate('navigator.serviceWorker.getRegistration().then(r=>r.update())')
 page.wait_for_function("(async()=>!!(await navigator.serviceWorker.getRegistration()).waiting || (await caches.keys()).includes("+json.dumps(M['cacheVersion'])+"))()",timeout=30000)
 page.close()
 page=c.new_page();page.goto(ORIGIN,wait_until='domcontentloaded');expect(page.locator('#android-download')).to_be_visible(timeout=25000);got(page)
 page.wait_for_function("caches.keys().then(a=>a.includes("+json.dumps(M['cacheVersion'])+")&&!a.includes('ward-conduct-review-5bd64115a652'))",timeout=30000)
 expect(page.get_by_role('button',name=re.compile(r'^QA Saved Before Update(?: Draft)?).to_be_visible();footer(page,TAG)
 c.set_offline(True);page.reload(wait_until='domcontentloaded');got(page)
 expect(page.get_by_text('QA Saved Before Update',exact=True).first).to_be_visible()
 expect(page.locator('#android-download a.apk-download')).to_have_attribute('href',URL)
 c.set_offline(False);c.close();browser.close()
 result['migration']='actual prior-cache→new-cache activation; local saved program retained; offline reload shows new APK'
 result['pass']=True
(OUT/'result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
server.shutdown()
)).first).to_be_visible();footer(page,TAG)
 c.set_offline(True);page.reload(wait_until='domcontentloaded');got(page)
 expect(page.get_by_role('button',name=re.compile(r'^QA Saved Before Update(?: Draft)?).to_be_visible()
 expect(page.locator('#android-download a.apk-download')).to_have_attribute('href',URL)
 c.set_offline(False);c.close();browser.close()
 result['migration']='actual prior-cache→new-cache activation; local saved program retained; offline reload shows new APK'
 result['pass']=True
(OUT/'result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
server.shutdown()
)).first).to_be_visible()
 expect(page.locator('#android-download a.apk-download')).to_have_attribute('href',URL)
 c.set_offline(False);c.close();browser.close()
 result['migration']='actual prior-cache→new-cache activation; local saved program retained; offline reload shows new APK'
 result['pass']=True
(OUT/'result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
server.shutdown()
