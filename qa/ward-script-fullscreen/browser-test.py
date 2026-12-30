import base64,gzip,json,pathlib,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent;OUT=R/'proof'
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/'candidate'),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':343,'checkedAt':'2026-12-30T00:40:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8881),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8881'
def mode(p,name):p.locator('.preview-mode-tabs').get_by_role('button',name=name,exact=True).click()
def rows(article):
 return article.locator(':scope > section, :scope > .ward-paper-body > .ward-paper-item > section').evaluate_all("""ss=>ss.map(s=>({label:s.querySelector(':scope > b')?.textContent||'',cue:s.querySelector(':scope > em.cue')?.textContent||'',body:s.querySelector(':scope > div')?.textContent||'',notes:[...s.querySelectorAll(':scope > em:not(.cue)')].map(x=>x.textContent).join('\\n')}))""")
def actual(reader):
 return reader.locator('.ward-script-row').evaluate_all("""ss=>ss.map(s=>({label:s.querySelector('h2')?.textContent||'',cue:s.querySelector('.ward-script-cue')?.textContent||'',body:s.querySelector('.ward-script-body')?.textContent||'',notes:s.querySelector('.ward-script-notes')?.textContent||''}))""")
def open_reader(p):
 trigger=p.locator('.ward-script-fullscreen-trigger');expect(trigger).to_be_visible(timeout=15000);expect(trigger).to_have_count(1)
 trigger.scroll_into_view_if_needed();p.wait_for_timeout(100);pos=p.evaluate('scrollY')
 before=p.evaluate("JSON.stringify(Object.entries(localStorage).filter(([k])=>k!=='ward-apk-cumulative-downloads-v1').sort())")
 trigger.click();reader=p.locator('dialog.ward-script-reader')
 expect(reader).to_be_visible();expect(reader).to_have_attribute('open','')
 return reader,trigger,pos,before
def within(p,r):
 rect=r.bounding_box();w,h=p.viewport_size['width'],p.viewport_size['height']
 assert rect and rect['width']>=w-2 and rect['height']>=h-2 and abs(rect['x'])<=2 and abs(rect['y'])<=2,rect
 stage=r.locator('.ward-script-stage');assert stage.evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
 assert r.locator('#ward-script-reader-close').is_visible()
def restore(p,reader,trigger,pos,before):
 expect(reader).to_have_count(0);expect(trigger).to_have_count(1);p.wait_for_function('(n)=>Math.abs(window.scrollY-n)<12',arg=pos)
 assert p.evaluate("JSON.stringify(Object.entries(localStorage).filter(([k])=>k!=='ward-apk-cumulative-downloads-v1').sort())")==before,'Reader must not write storage'
 assert trigger.evaluate('e=>document.activeElement===e'),'Focus not restored'
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block',reduced_motion='reduce')
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort())
  p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(origin);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
  if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
  p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click()
  expect(p.locator('.ward-editor-columns')).to_be_visible()
  p.get_by_label('Title',exact=True).fill('Synthetic fullscreen script')
  p.locator('.attendance-field input').fill('23')
  if w<680:p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click()
  else:p.locator('.ward-desktop-preview').click()
  mode(p,'Script')
  article=p.locator('.preview-layout > article');expect(article).to_be_visible();expect(article).to_contain_text('Synthetic fullscreen script')
  expect(p.locator('.ward-script-fullscreen-trigger')).to_be_visible()
  p.screenshot(path=str(OUT/f'preview-{w}.png'))
  source=rows(article);assert len(source)>3 and all(x['label'] for x in source),source
  reader,trigger,pos,before=open_reader(p);within(p,reader)
  assert source==actual(reader),'Reader must copy exact existing rows, cues, notes and text'
  expect(reader).to_contain_text('Synthetic fullscreen script')
  expect(reader).to_contain_text('Attendance: 23')
  p.screenshot(path=str(OUT/f'light-{w}.png'))
  reader.get_by_role('button',name='Increase text size',exact=True).click();expect(reader.locator('.ward-script-scale')).to_have_text('115%')
  for _ in range(3):reader.get_by_role('button',name='Increase text size',exact=True).click()
  expect(reader.locator('.ward-script-scale')).to_have_text('160%');expect(reader.get_by_role('button',name='Increase text size',exact=True)).to_be_disabled()
  within(p,reader)
  stage=reader.locator('.ward-script-stage');assert stage.evaluate('(e)=>e.scrollHeight>e.clientHeight')
  stage.evaluate('(e)=>e.scrollTo({top:e.scrollHeight,behavior:"instant"})');p.wait_for_function('Math.abs(document.querySelector(".ward-script-stage").scrollHeight-document.querySelector(".ward-script-stage").scrollTop-document.querySelector(".ward-script-stage").clientHeight)<4')
  last=reader.locator('.ward-script-row').last
  assert last.bounding_box()['y']+last.bounding_box()['height']<=stage.bounding_box()['y']+stage.bounding_box()['height']+3,'Last row clipped'
  p.screenshot(path=str(OUT/f'zoom-bottom-{w}.png'))
  p.keyboard.press('Escape');restore(p,reader,trigger,pos,before)
  assert source==rows(article)
  p.evaluate("window.wardAppearance.set('dark')");expect(p.locator('html')).to_have_attribute('data-ward-theme','dark')
  reader,trigger,pos,before=open_reader(p);within(p,reader);assert reader.evaluate('(e)=>getComputedStyle(e).backgroundColor')=='rgb(20, 37, 54)'
  expect(reader.locator('.ward-script-scale')).to_have_text('100%');p.screenshot(path=str(OUT/f'dark-{w}.png'))
  reader.get_by_role('button',name='Back',exact=True).click();restore(p,reader,trigger,pos,before)
  p.evaluate("window.wardAppearance.set('light')")
  # Read selected output language as rendered; not a separate translation pipeline.
  language=p.locator('.preview-toolbar select').first
  options=language.locator('option').evaluate_all('e=>e.map(x=>({v:x.value,t:x.textContent}))')
  opt=next((x for x in options if 'tagalog' in x['t'].lower()),None)
  assert opt is not None,options
  language.select_option(opt['v']);expect(article).to_have_attribute('lang','tl')
  translated=rows(article);reader,trigger,pos,before=open_reader(p)
  expect(reader).to_have_attribute('lang','tl');assert actual(reader)==translated
  reader.locator('#ward-script-reader-close').click();restore(p,reader,trigger,pos,before)
  language.select_option(next(x['v'] for x in options if x['t'].lower().strip()=='english'))
  mode(p,'Agenda');expect(p.locator('.ward-script-fullscreen-trigger')).to_have_count(0)
  mode(p,'Handout');expect(p.locator('.ward-script-fullscreen-trigger')).to_have_count(0)
  p.get_by_role('button',name='Fullscreen handout',exact=True).click();expect(p.locator('dialog.ward-fullscreen-handout')).to_be_visible()
  p.get_by_role('button',name='Close',exact=True).click();expect(p.locator('dialog.ward-fullscreen-handout')).to_have_count(0)
  mode(p,'Script');expect(p.locator('.ward-script-fullscreen-trigger')).to_have_count(1)
  if w<680:p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Edit',exact=True).click()
  else:p.get_by_role('button',name='Back',exact=True).click()
  expect(p.get_by_label('Title',exact=True)).to_have_value('Synthetic fullscreen script');expect(p.locator('.attendance-field input')).to_have_value('23')
  # A shared/public Script remains the same read-only page and gets no local reader control.
  doc={'l':0,'title':'Synthetic shared script','meta':'Example Ward','script':True,'paperStyle':{'frame':7,'mark':1,'header':1,'columns':0},'rows':[['Welcome','Public synthetic line']]}
  code=base64.urlsafe_b64encode(gzip.compress(json.dumps(doc).encode())).decode().rstrip('=')
  p.goto(origin+'/#program-v1='+code);expect(p.locator('article.sharedPaper')).to_be_visible();expect(p.locator('.ward-script-fullscreen-trigger')).to_have_count(0);expect(p.locator('dialog.ward-script-reader')).to_have_count(0)
  assert not errors,errors
  print('PASS exact script content, max-size scroll, light/dark, close/back/escape/position, language, Handout and shared isolation',w,h,flush=True)
  c.close()
 browser.close()
server.shutdown()
