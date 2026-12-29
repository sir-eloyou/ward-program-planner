"""Actual SPA route/upgrade/offline tests on a local fixture; no live personal data."""
import pathlib,sys,json,threading,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent;OUT=R/'proof-home';OUT.mkdir(exist_ok=True)
state={'new':False};old='ward-refresh-20261229-7';new='ward-refresh-20261229-home-only-8-review'
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('candidate' if state['new'] else 'release/public')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':176,'checkedAt':'2026-12-29T12:08:45Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8843),H);threading.Thread(target=server.serve_forever,daemon=True).start();ORIGIN='http://127.0.0.1:8843'
def ready(p,rev):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',rev)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def nav(p,name):
 if name=='Settings':
  b=p.locator('.desktop-ward-settings')
 else:b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def no_footer(p):
 expect(p.locator('#root footer')).to_have_count(0);expect(p.locator('#android-download')).to_have_count(0)
def home(p,check_count=True):
 expect(p.locator('#root .hero')).to_be_visible()
 expect(p.get_by_role('heading',name='Quick start',exact=True)).to_be_visible()
 expect(p.get_by_role('heading',name='My programs',exact=True)).to_have_count(0)
 expect(p.locator('.wp-controls')).to_have_count(0);expect(p.locator('.wp-entry')).to_have_count(0)
 expect(p.locator('#root footer')).to_have_count(1)
 f=p.locator('#android-download');expect(f).to_be_visible()
 expect(f.locator('a.apk-download')).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.12-rn-preview.1/Ward-Planner-v0.2.12.apk')
 if check_count:expect(f.locator('[data-apk-download-count] strong')).to_contain_text('176 total downloads')
def programs(p):
 expect(p.get_by_role('heading',name='My programs',exact=True)).to_be_visible()
 expect(p.locator('.wp-controls')).to_be_visible();no_footer(p)
def entry(p,title):return p.locator('.wp-entry').filter(has_text=title)
def open_entry(p,title):
 expect(entry(p,title)).to_have_count(1);entry(p,title).locator('.wp-title').click()
 expect(p.get_by_label('Title',exact=True)).to_have_value(title);no_footer(p)
def bounds(p):assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),p.viewport_size
def sw_cache(p,rev):
 p.wait_for_function("""async rev=>{if(!navigator.serviceWorker.controller)return false;const c=await caches.open(rev);const r=await c.match('/index.html');return r&&(await r.text()).includes('name="ward-release" content="'+rev+'"')}""",arg=rev,timeout=30000)
widths=[(320,740),(390,844),(768,1024),(844,390),(1366,900)]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 # A separate actual candidate preview pass before the saved-data upgrade regression.
 for width,height in [(390,844),(768,1024),(1366,900)]:
  state['new']=True;ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce',service_workers='block')
  ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith((ORIGIN,'data:','blob:')) else r.abort())
  p=ctx.new_page();p.set_default_timeout(12000);p.goto(ORIGIN);ready(p,new);home(p);bounds(p)
  p.screenshot(path=str(OUT/f'home-{width}-quick.png'),full_page=True);p.locator('#android-download').screenshot(path=str(OUT/f'home-footer-{width}-quick.png'))
  p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();no_footer(p);p.get_by_label('Title',exact=True).fill('DEMO Sunday Program')
  p.get_by_role('button',name='Back',exact=True).click();programs(p);expect(entry(p,'DEMO Sunday Program')).to_have_count(1)
  p.screenshot(path=str(OUT/f'programs-{width}-quick.png'),full_page=True)
  for section in ['Templates','Members','Settings']:
   nav(p,section);no_footer(p)
  nav(p,'Home');home(p);ctx.close();print('PASS actual preview',width,height,'Home footer and quick templates, Programs only card, other nav pages no footer')
 for width,height in widths:
  state['new']=False;ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
  ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith((ORIGIN,'data:','blob:')) else r.abort())
  p=ctx.new_page();p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda err:errors.append(str(err)));p.goto(ORIGIN);ready(p,old)
  # Reproduce old layout and seed a program/member before the online upgrade.
  expect(p.get_by_role('heading',name='My programs',exact=True)).to_be_visible();expect(p.locator('#root footer')).to_have_count(0)
  nav(p,'Members');expect(p.locator('#root footer')).to_have_count(1)
  p.locator('[data-directory-input]').fill('Demo Alice Santos');p.locator('.directory-search').get_by_role('button',name='Save',exact=True).click();expect(p.locator('.directory-name').filter(has_text='Demo Alice Santos')).to_be_visible()
  nav(p,'Dashboard');p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click()
  p.get_by_label('Title',exact=True).fill('DEMO retained program');p.locator('.attendance-field input').fill('10')
  pr=p.get_by_role('combobox',name='Presiding',exact=True);pr.click();p.locator('.wp-member-results').get_by_role('option',name='Demo Alice Santos',exact=True).click()
  p.get_by_role('button',name='Back',exact=True).click();expect(entry(p,'DEMO retained program')).to_have_count(1);sw_cache(p,old)
  # Online refresh switches to tested candidate; prior IndexedDB data is retained.
  state['new']=True;p.reload(wait_until='domcontentloaded');ready(p,new);home(p);sw_cache(p,new);bounds(p)
  p.evaluate("window.scrollTo(0,0)")
  p.screenshot(path=str(OUT/f'home-{width}.png'),full_page=True)
  p.locator('#android-download').screenshot(path=str(OUT/f'home-footer-{width}.png'))
  # Home browser print also hides the screen-only footer.
  p.emulate_media(media='print');expect(p.locator('#root footer')).to_be_hidden();p.emulate_media(media='screen')
  nav(p,'Programs');programs(p);expect(entry(p,'DEMO retained program')).to_have_count(1)
  p.screenshot(path=str(OUT/f'programs-{width}.png'),full_page=True)
  p.locator('.wp-controls input[type=search]').fill('retained');expect(entry(p,'DEMO retained program')).to_have_count(1);p.locator('.wp-controls input[type=search]').fill('no such fixture');expect(p.locator('.wp-entry')).to_have_count(0);p.locator('.wp-controls input[type=search]').fill('')
  p.locator('.wp-toggle').get_by_role('button',name='Grid',exact=True).click();expect(p.locator('.wp-programs.wp-grid')).to_be_visible();no_footer(p);bounds(p)
  p.locator('.wp-toggle').get_by_role('button',name='Calendar',exact=True).click();expect(p.locator('.wp-cal-day').first).to_be_visible();no_footer(p);bounds(p)
  p.locator('.wp-toggle').get_by_role('button',name='List',exact=True).click()
  p.get_by_role('button',name='Past',exact=True).click();no_footer(p);p.get_by_role('button',name='Upcoming',exact=True).click()
  entry(p,'DEMO retained program').locator('.wp-more').click();p.locator('.wp-menu').get_by_role('button',name='Archive',exact=True).click()
  p.get_by_role('button',name='Archived',exact=True).click();expect(entry(p,'DEMO retained program')).to_have_count(1);no_footer(p)
  entry(p,'DEMO retained program').locator('.wp-more').click();p.locator('.wp-menu').get_by_role('button',name='Restore',exact=True).click();p.get_by_role('button',name='Upcoming',exact=True).click()
  open_entry(p,'DEMO retained program');expect(p.locator('.attendance-field input')).to_have_value('10')
  expect(p.get_by_role('combobox',name='Presiding',exact=True)).to_have_value('Demo Alice Santos')
  p.get_by_role('button',name='Preview & print',exact=True).click();no_footer(p)
  p.emulate_media(media='print');no_footer(p);p.emulate_media(media='screen')
  p.get_by_role('button',name='Back',exact=True).click();no_footer(p)
  p.get_by_role('button',name='Back',exact=True).click();programs(p)
  # Create from dedicated Programs, then Back opens the saved list rather than a now-empty Home.
  p.get_by_role('button',name='New program',exact=True).click();no_footer(p)
  p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();no_footer(p)
  p.get_by_label('Title',exact=True).fill('DEMO new from Programs');p.get_by_role('button',name='Back',exact=True).click();programs(p);expect(entry(p,'DEMO new from Programs')).to_have_count(1)
  nav(p,'Templates');no_footer(p)
  nav(p,'Members');no_footer(p);expect(p.locator('.directory-name').filter(has_text='Demo Alice Santos')).to_be_visible()
  p.screenshot(path=str(OUT/f'members-{width}.png'),full_page=True)
  nav(p,'Settings');no_footer(p)
  nav(p,'Home');home(p);bounds(p)
  # Home quick start still creates a saved program, returning to Programs as well.
  p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();no_footer(p)
  p.get_by_label('Title',exact=True).fill('DEMO new from Home');p.get_by_role('button',name='Back',exact=True).click();programs(p);expect(entry(p,'DEMO new from Home')).to_have_count(1)
  open_entry(p,'DEMO retained program');p.get_by_role('button',name='Conduct',exact=True).click();no_footer(p)
  # Offline refresh returns Home, keeps APK count last-known and all prior programs.
  ctx.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p,new);home(p)
  expect(p.locator('[data-apk-download-count] strong')).to_contain_text('last known')
  nav(p,'Programs');programs(p);expect(entry(p,'DEMO retained program')).to_have_count(1);expect(entry(p,'DEMO new from Programs')).to_have_count(1);expect(entry(p,'DEMO new from Home')).to_have_count(1)
  open_entry(p,'DEMO retained program');expect(p.locator('.attendance-field input')).to_have_value('10')
  p.get_by_role('button',name='Back',exact=True).click();programs(p)
  ctx.set_offline(False);nav(p,'Home');home(p);bounds(p);assert not errors,errors
  ctx.close();print('PASS',width,height,'Home only footer, Home templates/no My Programs, Programs list/grid/calendar/search/status/archive, saved program & member & attendance, create/back, preview/print/conduct, online update & offline')
 browser.close()
server.shutdown()
