"""Actual web editor behavior, same saved names as existing directory, no live records."""
import os,json,pathlib,threading,re,sys
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent
OUT=R/'proof';OUT.mkdir(exist_ok=True)
state={'new':False};V='ward-refresh-20261229-member-picker-1'
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('picker' if state['new'] else 'candidate')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=b'{"status":"ok","counts":[{"tag":"v0.2.11-rn-preview.1","downloads":7}]}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8838),H);threading.Thread(target=server.serve_forever,daemon=True).start();ORIGIN='http://127.0.0.1:8838'
def ready(p):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def add(p,name):
 p.locator('[data-directory-input]').fill(name)
 p.locator('.directory-search').get_by_role('button',name='Save',exact=True).click()
 expect(p.locator('.directory-name').filter(has_text=name)).to_be_visible()
def new_program(p):p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click()
def new_field(p,name):return p.get_by_role('combobox',name=name,exact=True)
def opts(p):return p.locator('.wp-member-results').get_by_role('option')
def choose(p,name):p.locator('.wp-member-results').get_by_role('option',name=name,exact=True).click()
def assert_bounds(p):assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
def geometry(loc):return loc.evaluate("el=>{const r=el.closest('.wp-member-field').getBoundingClientRect();return {top:r.top,h:r.height,w:r.width}}")
results=[]
sizes=[(int(sys.argv[1]),int(sys.argv[2]))] if len(sys.argv)>2 else [(320,740),(390,844),(768,1024),(844,390),(1366,900)]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
 for width,height in sizes:
  for theme in ['light','dark']:
   state['new']=False;ctx=browser.new_context(viewport={'width':width,'height':height},color_scheme=theme,service_workers='block')
   ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith((ORIGIN,'data:','blob:')) else r.abort())
   p=ctx.new_page();errors=[];p.on('pageerror',lambda err:errors.append(str(err)));p.goto(ORIGIN);ready(p)
   nav(p,'Members')
   for name in ['Demo Alice Santos','Demo Ben Rivera','Demo Clara Reyes','Demo Dylan Castro','Demo Eva Cruz','Demo Francis Law']:add(p,name)
   nav(p,'Dashboard');new_program(p);p.get_by_label('Title',exact=True).fill('DEMO name-picker review')
   p.get_by_label('Presiding',exact=True).fill('Demo Alice Santos');p.get_by_label('Conducting',exact=True).fill('Manual visiting name')
   p.get_by_role('button',name='Back',exact=True).click()
   state['new']=True;p.reload(wait_until='domcontentloaded');ready(p)
   expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',V)
   p.locator('.wp-entry').filter(has_text='DEMO name-picker review').get_by_role('button',name='DEMO name-picker review Draft',exact=True).click()
   presiding=new_field(p,'Presiding');conducting=new_field(p,'Conducting')
   expect(presiding).to_have_value('Demo Alice Santos');expect(conducting).to_have_value('Manual visiting name')
   presiding.scroll_into_view_if_needed();before=geometry(presiding)
   presiding.click();expect(presiding).to_have_attribute('aria-expanded','true')
   expect(p.locator('.wp-member-results').get_by_role('option',name='Demo Alice Santos')).to_have_attribute('aria-selected','true')
   assert len(opts(p).all())==6
   popup=p.locator('.wp-member-results');expect(popup).to_be_visible()
   after=geometry(presiding);assert abs(before['h']-after['h'])<1,(before,after)
   bounds=popup.bounding_box();assert bounds and bounds['y']>=-1 and bounds['y']+bounds['height']<=height+2,bounds
   assert_bounds(p)
   p.screenshot(path=str(OUT/f'picker-{width}-{theme}.png'))
   presiding.fill('Demo Be');expect(opts(p)).to_have_count(2) # matched saved member plus explicit manual option
   expect(p.locator('.wp-member-results').get_by_role('option',name='Demo Ben Rivera')).to_be_visible()
   presiding.press('ArrowDown');presiding.press('Enter')
   expect(presiding).to_have_value('Demo Ben Rivera');expect(presiding).to_have_attribute('aria-expanded','false')
   # Chevron opens same floating list and selected indicator changes.
   presiding.locator('xpath=..').get_by_role('button',name='Show member names').click()
   expect(p.locator('.wp-member-results').get_by_role('option',name='Demo Ben Rivera')).to_have_attribute('aria-selected','true')
   presiding.press('Escape');expect(presiding).to_have_attribute('aria-expanded','false')
   conducting.scroll_into_view_if_needed();conducting.fill('Demo visiting guest')
   expect(p.locator('.wp-member-results').get_by_role('option',name='Use typed name: Demo visiting guest',exact=True)).to_be_visible()
   choose(p,'Use typed name: Demo visiting guest')
   expect(conducting).to_have_value('Demo visiting guest')
   conducting.click();expect(conducting).to_have_attribute('aria-expanded','true')
   p.get_by_label('Title',exact=True).click();expect(conducting).to_have_attribute('aria-expanded','false')
   # An actual assignment item reuses the same picker; the existing hymn picker still renders.
   prayer=p.locator('details.programItem').filter(has_text='Opening prayer').first
   prayer.locator(':scope > summary').click();prayer_name=prayer.locator('[data-member-name-input]')
   expect(prayer_name).to_be_visible();prayer_name.click()
   choose(p,'Demo Clara Reyes');expect(prayer_name).to_have_value('Demo Clara Reyes')
   hymn=p.locator('details.programItem').filter(has_text='Opening hymn').first
   hymn.locator(':scope > summary').click();expect(hymn.locator('.compact-hymn-picker')).to_be_visible()
   assert p.locator('[data-member-name-input]').count()>=4
   p.get_by_role('button',name='Back',exact=True).click()
   p.reload(wait_until='domcontentloaded');ready(p)
   p.locator('.wp-entry').filter(has_text='DEMO name-picker review').get_by_role('button',name='DEMO name-picker review Draft',exact=True).click()
   expect(new_field(p,'Presiding')).to_have_value('Demo Ben Rivera')
   expect(new_field(p,'Conducting')).to_have_value('Demo visiting guest')
   nav(p,'Members')
   expect(p.locator('.directory-name').filter(has_text='Demo Ben Rivera')).to_be_visible()
   # Manual name still visible as assignment but not auto-saved as a directory name.
   expect(p.locator('.directory-row').filter(has_text='Demo visiting guest').get_by_role('button',name='Save name: Demo visiting guest')).to_be_visible()
   assert not errors,errors
   results.append({'width':width,'height':height,'theme':theme,'preserved-old-names':True,'search-select-check-manual-back-reload':True,'no-layout-jump':True,'popup-fits':True,'no-page-errors':True})
   print('PASS',results[-1],flush=True);ctx.close()
 browser.close()
(OUT/'picker-test-results.json').write_text(json.dumps(results,indent=2)+'\n')
server.shutdown()
