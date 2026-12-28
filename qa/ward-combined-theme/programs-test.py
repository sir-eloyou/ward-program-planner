"""Actual compact program view integration against isolated loopback web source; no real records/network."""
import json,pathlib,threading,urllib.parse,re,subprocess,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path.cwd()/'ward-central-bikol-review';P=R/'public';OUT=R/('program-views-evidence-'+os.environ.get('WARD_TEST_THEME','light'));OUT.mkdir(exist_ok=True)
state={'programs':{},'posts':0}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(P),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def data(self,status,b,m):
  self.send_response(status);self.send_header('Content-Type',m);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_GET(self):
  u=urllib.parse.urlparse(self.path)
  if u.path=='/api/apk-download-count':return self.data(200,b'{"status":"ok","counts":[{"tag":"v0.2.10-rn-preview.1","downloads":12}]}','application/json')
  if u.path in ['/api/program','/.netlify/functions/program']:
   key=urllib.parse.parse_qs(u.query).get('id',[''])[0];b=state['programs'].get(key)
   return self.data(200 if b else 404,b or b'','application/octet-stream')
  return super().do_GET()
 def do_POST(self):
  u=urllib.parse.urlparse(self.path);key=urllib.parse.parse_qs(u.query).get('id',[''])[0]
  if u.path not in ['/api/program','/.netlify/functions/program'] or not re.fullmatch('[a-f0-9]{64}',key):return self.data(400,b'','text/plain')
  state['programs'][key]=self.rfile.read(int(self.headers['Content-Length']));state['posts']+=1;return self.data(201,b'','text/plain')
s=ThreadingHTTPServer(('127.0.0.1',8806),H);threading.Thread(target=s.serve_forever,daemon=True).start();O='http://127.0.0.1:8806'
def btn(p,label):return p.get_by_role('button',name=label,exact=True).first
def ready(p):
 expect(p.locator('#android-download')).to_be_visible(timeout=30000)
 a=p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':
  expect(a).to_be_visible(timeout=20000);a.click()
  expect(p.locator('.planner-advisory')).not_to_be_visible()
 expect(p.locator('.wp-controls')).to_be_visible(timeout=20000)
def get_state(p):
 return p.evaluate('''()=>new Promise((resolve,reject)=>{const req=indexedDB.open("ward-planner");req.onerror=()=>reject(req.error);req.onsuccess=()=>{const db=req.result,tx=db.transaction("state","readonly"),q=tx.objectStore("state").get(1);q.onsuccess=()=>{resolve(q.result);db.close()};q.onerror=()=>reject(q.error)}})''')
def seed(p):
 btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA Template Only');btn(p,'Back').click()
 expect(p.get_by_role('button',name='QA Template Only Draft',exact=True)).to_be_visible()
 p.wait_for_timeout(500)
 return p.evaluate('''()=>new Promise((resolve,reject)=>{const q=indexedDB.open("ward-planner");q.onerror=()=>reject(q.error);q.onsuccess=()=>{const db=q.result,tx=db.transaction("state","readwrite"),st=tx.objectStore("state"),get=st.get(1);get.onsuccess=()=>{const state=get.result,base=state.list[0],today=new Date();today.setHours(12,0,0,0);const day=offset=>{let x=new Date(today);x.setDate(x.getDate()+offset);return x.getFullYear()+"-"+String(x.getMonth()+1).padStart(2,"0")+"-"+String(x.getDate()).padStart(2,"0")};let rows=Array.from({length:24},(_,i)=>({...structuredClone(base),id:"qa-program-"+String(i+1).padStart(2,"0"),title:"QA Program "+String(i+1).padStart(2,"0"),day:day(Math.floor(i/2)+1),time:i%2?"10:30":"09:00",duration:"60",attendance:i%4===0?null:i===1?0:10+i,ward:i===23?"QA Search Ward":""}));rows.push({...structuredClone(base),id:"qa-past",title:"QA Past Program",day:day(-1),attendance:5},{...structuredClone(base),id:"qa-archived",title:"QA Archived Program",day:day(2),archived:true,attendance:7});state.list=rows;st.put(state);tx.oncomplete=()=>{resolve({first:rows[0].day,count:rows.length});db.close()};tx.onerror=()=>reject(tx.error)}}})''')
def view(p,v):btn(p,v).click();expect(p.locator('.wp-toggle button[aria-pressed=true]')).to_have_text(v)
def programs_route(p,width):
 if width<768:
  p.locator(".ward-mobile-nav-toggle").click();p.get_by_role("menuitem",name="Programs",exact=True).click()
 else:p.locator(".desktop-ward-nav").get_by_role("button",name="Programs",exact=True).click()
 expect(p.locator(".wp-controls")).to_be_visible()
def menu(p,idx=0):p.locator('.wp-entry .wp-more').nth(idx).click();expect(p.locator('.wp-entry .wp-menu')).to_be_visible()
def page_count(p,label):expect(p.locator('.wp-pagination')).to_contain_text(label)
def menu_action(p,label):p.locator('.wp-menu').get_by_role('button',name=label,exact=True).click()
def check_footer(p):expect(p.locator('#android-download a.apk-download')).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.10-rn-preview.1/Ward-Planner-v0.2.10.apk')
results=[]
with sync_playwright() as pw:
 for engine,width,height in [('chromium',320,740),('chromium',390,844),('chromium',768,1024),('chromium',844,390),('chromium',1366,900),('webkit',390,844),('webkit',768,1024),('webkit',1366,900)]:
  b=pw.chromium.launch(args=['--no-sandbox']) if engine=='chromium' else pw.webkit.launch()
  c=b.new_context(viewport={'width':width,'height':height},service_workers='block',accept_downloads=True,color_scheme=os.environ.get('WARD_TEST_THEME','light'))
  p=c.new_page();errors=[];external=[]
  p.on('pageerror',lambda err:errors.append(str(err)))
  p.route('**/*',lambda route:route.continue_() if route.request.url.startswith((O,'data:','blob:')) else (external.append(route.request.url),route.abort()))
  p.goto(O);ready(p);fixture=seed(p);p.reload(wait_until='domcontentloaded');ready(p);check_footer(p);programs_route(p,width)
  expect(p.locator('.wp-count')).to_have_text('24 programs');expect(p.locator('.wp-entry')).to_have_count(8);page_count(p,'1–8 of 24')
  expect(p.locator('.attendance-highlight')).to_have_count(0)
  expect(p.locator('.wp-attendance-number').nth(0)).to_have_text('—')
  expect(p.locator('.wp-attendance-number').nth(1)).to_have_text('0')
  expect(p.locator('.wp-attendance-number').nth(2)).to_have_text('12')
  expect(p.locator('.wp-attendance-label').nth(0)).to_contain_text('Not recorded')
  assert p.locator('.wp-attendance-number').first.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')>=19
  assert p.locator('.wp-attendance-strip svg').count()==8
  assert p.locator('.wp-attendance-strip svg').first.is_visible()
  assert p.locator('.wp-attendance-number').first.evaluate('(e)=>getComputedStyle(e).paddingTop')=='0px'
  assert all(x['scroll']<=x['client']+1 for x in p.locator('.wp-attendance-strip').evaluate_all('(els)=>els.map(e=>({scroll:e.scrollWidth,client:e.clientWidth}))'))
  p.locator('.wp-entry').first.scroll_into_view_if_needed();p.locator('.wp-entry').first.screenshot(path=str(OUT/f'{engine}-{width}-attendance-list.png'))
  # Search page reset and matches across all 24, not just first page.
  btn(p,'Next page').click();page_count(p,'9–16 of 24');p.get_by_role('searchbox',name='Search programs…').fill('QA Program 24')
  expect(p.locator('.wp-entry')).to_have_count(1);expect(p.locator('.wp-entry')).to_contain_text('QA Program 24');assert not p.locator('.wp-pagination').count()
  p.get_by_role('searchbox',name='Search programs…').fill('QA Search Ward');expect(p.locator('.wp-entry')).to_have_count(1);expect(p.locator('.wp-entry')).to_contain_text('QA Program 24')
  p.get_by_role('searchbox',name='Search programs…').fill('zzzz no match');expect(p.locator('.wp-entry')).to_have_count(0);expect(p.get_by_text('No matching programs.',exact=True)).to_be_visible()
  p.get_by_role('searchbox',name='Search programs…').fill('');page_count(p,'1–8 of 24')
  assert p.locator('.wp-entry .wp-desc').first.evaluate('(el)=>el.getBoundingClientRect().width')>=94,(engine,width,'list description collapsed')
  assert p.locator('.wp-entry').first.evaluate('(el)=>el.getBoundingClientRect().height')<=140,(engine,width,'list no longer compact')
  p.locator('.wp-controls').scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{width}-List.png'),full_page=True)
  view(p,'Grid');expect(p.locator('.wp-entry')).to_have_count(8)
  expect(p.locator('.wp-attendance-number').nth(1)).to_have_text('0');p.locator('.wp-entry').first.screenshot(path=str(OUT/f'{engine}-{width}-attendance-grid.png'))
  cols=p.locator('.wp-grid').evaluate('(el)=>getComputedStyle(el).gridTemplateColumns.split(" ").length')
  expected=2 if width<680 else 3 if width<1060 else 4
  assert cols==expected,(width,cols,expected)
  p.screenshot(path=str(OUT/f'{engine}-{width}-Grid-before-geometry.png'),full_page=True)
  print('GRID GEOMETRY',engine,width,p.locator('.wp-grid .wp-entry').first.evaluate('(el)=>{const a=el.querySelector(".wp-actions"),c=el.querySelector(".wp-direct-conduct");return {entry:el.getBoundingClientRect().width,actions:a.getBoundingClientRect().width,conduct:c.getBoundingClientRect().width,display:getComputedStyle(a).display,columns:getComputedStyle(a).gridTemplateColumns,scroll:c.scrollWidth,client:c.clientWidth}}'),flush=True)
  assert p.locator('.wp-grid .wp-direct-conduct').first.evaluate('(el)=>el.getBoundingClientRect().width')>=60,(engine,width,'grid Conduct clipped')
  assert p.locator('.wp-grid .wp-direct-conduct').first.evaluate('(el)=>el.scrollWidth<=el.clientWidth+2'),(engine,width,'grid action overflow')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(engine,width)
  p.locator('.wp-controls').scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{width}-Grid.png'),full_page=True)
  view(p,'Calendar');expect(p.locator('.wp-calendar')).to_be_visible();p.get_by_label('Date',exact=True).fill(fixture['first'])
  expect(p.locator('.wp-agenda .wp-entry')).to_have_count(2);expect(p.locator('.wp-agenda')).to_contain_text('QA Program 01')
  p.locator('.wp-controls').scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{width}-Calendar.png'),full_page=True)
  assert p.locator('.wp-agenda .wp-desc').first.evaluate('(el)=>el.getBoundingClientRect().width')>=88,(engine,width,'agenda description collapsed')
  p.get_by_label('Date',exact=True).fill('2027-01-31');expect(p.locator('[data-program-date]')).to_have_count(31)
  btn(p,'Next month').click();expect(p.locator('[data-program-date]')).to_have_count(28);expect(p.get_by_label('Date',exact=True)).to_have_value('2027-02-28')
  btn(p,'Next month').click();expect(p.locator('[data-program-date]')).to_have_count(31)
  btn(p,'Next month').click();expect(p.locator('[data-program-date]')).to_have_count(30)
  p.get_by_label('Date',exact=True).fill('2028-02-05');expect(p.locator('[data-program-date]')).to_have_count(29)
  p.screenshot(path=str(OUT/f'{engine}-{width}-February-leap.png'),full_page=True)
  view(p,'List');btn(p,'Past').click();expect(p.locator('.wp-entry')).to_have_count(1);expect(p.locator('.wp-entry')).to_contain_text('QA Past Program')
  btn(p,'Archived').click();expect(p.locator('.wp-entry')).to_have_count(1);expect(p.locator('.wp-entry')).to_contain_text('QA Archived Program')
  btn(p,'Upcoming').click();page_count(p,'1–8 of 24')
  # Existing Share, Edit, Conduct, archive/restore, delete remain actual app callbacks.
  if engine=='chromium' and width==390:
   menu(p);menu_action(p,'Share');expect(p.locator('dialog.share')).to_be_visible()
   p.screenshot(path=str(OUT/'mobile-share-action.png'));btn(p,'Close').click();expect(p.locator('.wp-controls')).to_be_visible()
   menu(p);menu_action(p,'Edit');expect(p.get_by_label('Title',exact=True)).to_have_value('QA Program 01');btn(p,'Back').click()
   menu(p);menu_action(p,'Conduct');expect(p.locator('.live .conductTimer')).to_be_visible();p.screenshot(path=str(OUT/'mobile-conduct-action.png'));btn(p,'Edit').click();btn(p,'Back').click()
   menu(p);menu_action(p,'Archive');expect(p.locator('.wp-count')).to_have_text('23 programs');btn(p,'Archived').click();expect(p.locator('.wp-entry')).to_have_count(2)
   p.get_by_role('searchbox',name='Search programs…').fill('QA Program 01');menu(p);menu_action(p,'Restore');p.get_by_role('searchbox',name='Search programs…').fill('');btn(p,'Upcoming').click();page_count(p,'1–8 of 24')
   btn(p,'Next page').click();btn(p,'Next page').click();page_count(p,'17–24 of 24')
   for _ in range(8):
    menu(p);p.once('dialog',lambda d:d.accept());menu_action(p,'Delete')
   page_count(p,'9–16 of 16');expect(p.locator('.wp-entry')).to_have_count(8);p.wait_for_timeout(350);assert len(get_state(p)['list'])==18
   p.screenshot(path=str(OUT/'mobile-page-clamped-after-delete.png'),full_page=True)
  else:assert len(get_state(p)['list'])==26
  if engine=='chromium' and width==390:
   for idx,label in [(1,'Maghanap ng programa…'),(2,'Pangitaa ang programa…'),(3,'Maghanap nin programa…')]:
    p.locator('header .languageToggle').click();p.get_by_role('menuitemradio').nth(idx).click()
    expect(p.get_by_role('searchbox',name=label)).to_be_visible()
    p.screenshot(path=str(OUT/f'localized-{idx}-programs.png'),full_page=True)
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
   p.locator('header .languageToggle').click();p.get_by_role('menuitemradio').nth(0).click()
  view(p,'Grid');p.reload(wait_until='domcontentloaded');ready(p);expect(p.locator('.wp-toggle button[aria-pressed=true]')).to_have_text('Grid')
  assert not errors+external,(engine,width,errors,external)
  results.append({'engine':engine,'width':width,'pagination':True,'gridColumns':cols,'calendarMonths':[31,28,31,30,29],'searchFilterStore':True})
  print('PASS',results[-1],flush=True);c.close();b.close()
(OUT/'result.json').write_text(json.dumps(results,indent=2));s.shutdown()
