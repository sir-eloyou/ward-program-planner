"""Synthetic actual-browser regression and v6->Members update compatibility."""
import os,json,pathlib,threading,re,sys
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent
OUT=R/'proof'; OUT.mkdir(exist_ok=True)
state={'new':False}
V6='ward-refresh-20261228-6'; NEXT='ward-refresh-20261229-members-1'
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):
  super().__init__(*a,directory=str(R/('candidate' if state['new'] else 'baseline')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):
  self.send_header('Cache-Control','no-cache,max-age=0,must-revalidate');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','counts':[{'tag':'v0.2.11-rn-preview.1','downloads':7}]}).encode()
   self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8837),H);threading.Thread(target=server.serve_forever,daemon=True).start();ORIGIN='http://127.0.0.1:8837'
def ready(p):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 elif name=='Settings' and p.locator('.desktop-ward-settings').is_visible():p.locator('.desktop-ward-settings').click()
 else:
  p.locator('.ward-mobile-nav-toggle').click()
  p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def saved(p,name):
 expect(p.locator('.directory-name').filter(has_text=name)).to_be_visible()
def add(p,name):
 p.locator('[data-directory-input]').fill(name)
 p.locator('.directory-search').get_by_role('button',name='Save',exact=True).click()
 saved(p,name)
def controlled(p,version):
 p.wait_for_function("(async()=>{const r=await navigator.serviceWorker.getRegistration(); return r?.active?.state==='activated'&&!r.installing&&!r.waiting&&navigator.serviceWorker.controller===r.active&&(await caches.keys()).includes("+json.dumps(version)+")})()",timeout=30000)
def heading(p,name):
 expect(p.locator('main h1')).to_have_text(name)
def assert_no_directory(p):
 expect(p.locator('main .compact-directory')).to_have_count(0)
 expect(p.locator('main').get_by_role('button',name='Members',exact=True)).to_have_count(0)
def bounds(p):assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),p.evaluate('({scroll:document.documentElement.scrollWidth,width:innerWidth})')
def pick_type(p,label):
 p.get_by_role('button',name=label,exact=True).first.click()

sizes=[(int(sys.argv[1]),int(sys.argv[2]))] if len(sys.argv)>2 else [(320,740),(390,844),(768,1024),(844,390),(1024,768),(1366,900)]
results=[]
with sync_playwright() as pw:
 exe=os.getenv('CHROMIUM_EXECUTABLE')
 browser=pw.chromium.launch(executable_path=exe,args=['--no-sandbox'])
 for w,h in sizes:
  for mode in ['light','dark']:
   state['new']=False
   context=browser.new_context(viewport={'width':w,'height':h},color_scheme=mode)
   # Local server owns all application API calls. Avoid Playwright routing, which disables HTTP cache\n   # and can change Chromium service-worker navigation semantics during offline reload.
   p=context.new_page();errors=[];p.on('pageerror',lambda er:errors.append(str(er)))
   p.goto(ORIGIN);ready(p);controlled(p,V6)
   # Seed the old release through real visible controls.
   p.locator('main').get_by_role('button',name='Members',exact=True).click()
   add(p,'Demo Alice Santos');add(p,'Demo Ben Rivera');add(p,'Demo Clara Reyes')
   pick_type(p,'Sacrament Meeting')
   p.get_by_label('Title',exact=True).fill('DEMO preserved program')
   p.get_by_label(re.compile('Attendance \\(actual headcount\\)')).fill('17')
   p.get_by_label('Presiding',exact=True).fill('Demo Alice Santos')
   p.get_by_role('button',name='Back',exact=True).click()
   expect(p.locator('.wp-entry').filter(has_text='DEMO preserved program')).to_be_visible()
   # Normal refresh updates the app shell, retaining the same persisted member and program stores.
   state['new']=True;p.reload(wait_until='domcontentloaded');ready(p);controlled(p,NEXT)
   expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',NEXT)
   assert_no_directory(p);bounds(p);expect(p.locator('#root footer')).to_have_count(0)
   expect(p.locator('.wp-entry').filter(has_text='DEMO preserved program').locator('.wp-attendance-number')).to_have_text('17')
   p.screenshot(path=str(OUT/f'home-{w}-{mode}.png'))
   nav(p,'Members');heading(p,'Members');bounds(p);expect(p.locator('#root footer')).to_be_visible()
   expect(p.locator('#android-download .apk-download')).to_have_attribute('href',re.compile('v0.2.11-rn-preview.1'))
   for name in ['Demo Alice Santos','Demo Ben Rivera','Demo Clara Reyes']:saved(p,name)
   expect(p.locator('.wp-controls')).to_have_count(0)
   p.locator('.directory-name').filter(has_text='Demo Alice Santos').click()
   expect(p.locator('.directory-history-entry').filter(has_text='DEMO preserved program')).to_be_visible()
   p.screenshot(path=str(OUT/f'members-{w}-{mode}.png'))
   # Assignment history navigates to exact persisted program, and return goes to Members.
   p.locator('.directory-history-entry').filter(has_text='DEMO preserved program').click()
   expect(p.get_by_label('Title',exact=True)).to_have_value('DEMO preserved program')
   expect(p.get_by_label(re.compile('Attendance \\(actual headcount\\)'))).to_have_value('17')
   expect(p.get_by_label('Presiding',exact=True)).to_have_value('Demo Alice Santos')
   p.get_by_role('button',name='Back',exact=True).click();heading(p,'Members')
   # Search and save on dedicated page. Remove only a synthetic name.
   p.locator('[data-directory-input]').fill('Ben')
   saved(p,'Demo Ben Rivera');expect(p.locator('.directory-name').filter(has_text='Demo Alice Santos')).to_have_count(0)
   add(p,'Demo Derek Lopez')
   p.locator('[data-directory-input]').fill('Derek');saved(p,'Demo Derek Lopez')
   p.once('dialog',lambda dlg:dlg.accept())
   p.locator('.directory-row').filter(has_text='Demo Derek Lopez').locator('.directory-name-action').click()
   expect(p.locator('.directory-name').filter(has_text='Demo Derek Lopez')).to_have_count(0)
   p.locator('[data-directory-input]').fill('')
   # Remaining pages still accessible; no duplicate Members button inside main.
   nav(p,'Programs');heading(p,'My programs');assert_no_directory(p);bounds(p);expect(p.locator('#root footer')).to_be_visible()
   expect(p.locator('.wp-entry').filter(has_text='DEMO preserved program').locator('.wp-attendance-number')).to_have_text('17')
   p.locator('.wp-search input').fill('DEMO preserved');expect(p.locator('.wp-entry')).to_have_count(1)
   p.locator('.wp-toggle').get_by_role('button',name='Grid',exact=True).click()
   expect(p.locator('.wp-programs')).to_have_class(re.compile('wp-grid'))
   p.locator('.wp-toggle').get_by_role('button',name='Calendar',exact=True).click()
   expect(p.locator('.wp-calendar')).to_be_visible()
   p.locator('.wp-toggle').get_by_role('button',name='List',exact=True).click()
   p.locator('.wp-search input').fill('')
   nav(p,'Templates');heading(p,'Templates');expect(p.locator('#root footer')).to_be_visible()
   nav(p,'Settings');heading(p,'Settings');expect(p.locator('#root footer')).to_be_visible()
   nav(p,'Dashboard');assert_no_directory(p);expect(p.locator('#root footer')).to_have_count(0)
   nav(p,'Members');heading(p,'Members')
   for name in ['Demo Alice Santos','Demo Ben Rivera','Demo Clara Reyes']:saved(p,name)
   # Offline reload still loads the new page/nav and retained data.
   # Verify both cached navigation entries and active version before emulating a disconnected browser.\n   cached=p.evaluate("""async rev=>{const c=await caches.open(rev);return {root:(await (await c.match('/')).text()).includes(rev),index:(await (await c.match('/index.html')).text()).includes(rev),controller:navigator.serviceWorker.controller?.state,keys:await caches.keys()}}""",NEXT)\n   print('Offline preflight',w,mode,cached,flush=True)\n   assert cached['root'] and cached['index'],cached\n   controlled(p,NEXT);context.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p)
   expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',NEXT)
   nav(p,'Members');heading(p,'Members');saved(p,'Demo Alice Santos')
   assert not errors,errors
   results.append({'width':w,'height':h,'theme':mode,'v6Migration':'one normal refresh + saved members and 17 attendance retained','dedicatedMembers':'Home and Programs shortcut removed; search/add/remove/history/back and offline verified','programs':'List/Grid/Calendar/search preserved','navigation':'Dashboard, Programs, Templates, Members, Settings all reachable','footer':'Only hidden at Home; retained elsewhere and exact APK link visible','pageErrors':errors})
   print('PASS',results[-1],flush=True)
   context.close()
 browser.close()
(OUT/'test-results.json').write_text(json.dumps(results,indent=2)+'\n')
server.shutdown()
