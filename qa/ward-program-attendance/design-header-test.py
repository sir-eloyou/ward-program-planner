"""Actual combined product theme verification with synthetic local records (no external data)."""
import json,pathlib,threading,re,urllib.parse,subprocess,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path('ward-central-bikol-review');P=R/'public';OUT=R/'design-header-evidence';OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(P),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path.startswith('/api/apk-download-count'):
   data=b'{"status":"ok","counts":[{"tag":"v0.2.10-rn-preview.1","downloads":12}]}';self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8823),H);threading.Thread(target=server.serve_forever,daemon=True).start();O='http://127.0.0.1:8812'
def btn(p,name):return p.get_by_role('button',name=name,exact=True).first
def ready(p):
 expect(p.locator('#android-download')).to_be_visible(timeout=30000)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':
  a=p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True);expect(a).to_be_visible(timeout=20000);a.click()
def route(p,name,w):
 if w<768:
  p.locator('.ward-mobile-nav-toggle').click();p.get_by_role('menuitem',name=name,exact=True).click()
 elif name=='Settings':p.locator('.desktop-ward-settings').click()
 else:p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True).click()
def mode(p,x):expect(p.locator('html')).to_have_attribute('data-ward-theme',x)
def snap(p,name,loc=None):
 if loc:loc.scroll_into_view_if_needed()
 p.screenshot(path=str(OUT/(name+'.png')),full_page=True)
def rgb(p,loc,prop='color'):return loc.evaluate('(el,prop)=>getComputedStyle(el)[prop]',prop)
def contrast(c,d):
 def nums(x):
  a=list(map(float,re.findall(r'[\d.]+',x)))[:3];return sum(k*((n/255)/12.92 if n/255<=.04045 else (((n/255)+.055)/1.055)**2.4) for n,k in zip(a,[.2126,.7152,.0722]))
 return (max(nums(c),nums(d))+.05)/(min(nums(c),nums(d))+.05)
def hero(p,t):
 h=p.locator('.hero');expect(h).to_be_visible()
 value=h.evaluate("(el)=>{const a=getComputedStyle(el,'::after'),b=el.getBoundingClientRect();return {bg:a.backgroundImage,iw:parseFloat(a.width),ih:parseFloat(a.height),w:b.width,margin:a.margin,padding:getComputedStyle(el).padding}}")
 assert ('valley-complete-91c09e6b2ea1.webp' in value['bg'] if t=='light' else 'ward-hero-dark-trace-' in value['bg']),value
 assert abs(value['iw']-value['w'])<=2 and abs(value['iw']/value['ih']-1372/778)<.02 and value['padding']=='0px',value
 wide=p.evaluate("matchMedia('(min-width:1000px), (min-width:768px) and (orientation:landscape)').matches")
 if wide:
  bounds=h.evaluate("el=>{const a=el.getBoundingClientRect(),b=el.querySelector('button').getBoundingClientRect(),d=el.querySelector(':scope>div').getBoundingClientRect(),h=el.querySelector('h1').getBoundingClientRect();return {width:b.width,height:b.height,left:Math.abs(b.left-h.left),subLeft:Math.abs(b.left-d.left),gap:b.top-d.bottom,artGap:a.bottom-parseFloat(getComputedStyle(el,'::after').height)-b.bottom,hit:el.querySelector('button').contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}}")
  # Action sits beneath subtitle, aligned to heading and subtitle, above unchanged full-width artwork.
  assert bounds['width']>=190 and bounds['height']>=64 and bounds['left']<=2 and bounds['subLeft']<=2 and 8<=bounds['gap']<=25 and 12<=bounds['artGap']<=32,bounds
  assert contrast(rgb(p,h.locator('button')),rgb(p,h.locator('button'),'backgroundColor'))>=4.5
 else:
  assert h.evaluate("el=>{const b=el.getBoundingClientRect();return Math.max(el.querySelector('button').getBoundingClientRect().bottom,el.querySelector(':scope>div').getBoundingClientRect().bottom)<=b.bottom-parseFloat(getComputedStyle(el,'::after').height)+2}")
 assert h.evaluate("el=>getComputedStyle(el).overflow==='hidden'")
def choose(p,name):
 card=p.locator('.ward-appearance-card');expect(card).to_be_visible();card.get_by_role('button',name=re.compile('^'+name)).click();expect(card.get_by_role('button',name=re.compile('^'+name))).to_have_attribute('aria-pressed','true')
def overflow(p):assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')

def get_state(p):
 return p.evaluate('''()=>new Promise((resolve,reject)=>{const req=indexedDB.open("ward-planner");req.onerror=()=>reject(req.error);req.onsuccess=()=>{const db=req.result,tx=db.transaction("state","readonly"),q=tx.objectStore("state").get(1);q.onsuccess=()=>{resolve(q.result);db.close()};q.onerror=()=>reject(q.error)}})''')
def papercheck(p,paper,frame,mark):
 expect(paper).to_be_visible()
 expect(paper.locator('.folio')).to_have_class(re.compile('frame-'+str(frame)+r'\b'))
 if mark==6:expect(paper.locator('.churchSymbol')).to_have_count(0)
 elif mark==0:expect(paper.locator('.churchSymbol')).to_be_visible()
 else:expect(paper.locator('.churchSymbol.neutral-mark')).to_be_visible()
 assert rgb(p,paper,'backgroundColor')=='rgb(255, 255, 255)'
results=[]
with sync_playwright() as pw:
 for engine,w,h in [('chromium',320,740),('chromium',390,844),('chromium',768,1024),('chromium',844,390),('chromium',1366,900),('webkit',390,844),('webkit',768,1024),('webkit',1366,900)]:
  b=pw.chromium.launch(args=['--no-sandbox']) if engine=='chromium' else pw.webkit.launch()
  c=b.new_context(viewport={'width':w,'height':h},service_workers='block',color_scheme='dark',accept_downloads=True)
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((O,'data:','blob:')) else r.abort())
  p=c.new_page();p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(O);ready(p);mode(p,'dark')
  btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA design selector program')
  aside=p.locator('.columns aside');toolbar=aside.locator('.program-view-toolbar');expect(toolbar).to_be_visible()
  toolbar.scroll_into_view_if_needed();overflow(p)
  assert toolbar.get_by_role('button',name='Design',exact=True).count()==1
  assert p.locator('.preview-design').count()==1
  expect(toolbar.get_by_role('button',name='Script',exact=True)).to_have_attribute('aria-pressed','true')
  p.screenshot(path=str(OUT/f'{engine}-{w}-collapsed-dark.png'))
  design=toolbar.get_by_role('button',name='Design',exact=True);design.click()
  chooser=aside.locator('#preview-design-options');expect(chooser).to_be_visible()
  assert chooser.locator('fieldset').count()==2
  assert chooser.locator('fieldset').nth(0).get_by_role('button').count()==7
  assert chooser.locator('fieldset').nth(1).get_by_role('button').count()==7
  chooser.get_by_role('button',name='Classic double',exact=True).click()
  chooser.get_by_role('button',name='Open book',exact=True).click()
  paper=aside.locator('article');papercheck(p,paper,2,1)
  chooser.scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{w}-expanded-dark.png'))
  for name in ['Agenda','Handout','Script']:
   toolbar.get_by_role('button',name=name,exact=True).click()
   expect(toolbar.get_by_role('button',name=name,exact=True)).to_have_attribute('aria-pressed','true')
   papercheck(p,paper,2,1);expect(chooser).to_be_visible();overflow(p)
  toolbar.get_by_label('Language',exact=True).select_option('1');papercheck(p,paper,2,1)
  toolbar.get_by_label('Language',exact=True).select_option('0');papercheck(p,paper,2,1)
  chooser.get_by_role('button',name='No symbol',exact=True).click();papercheck(p,paper,2,6)
  chooser.get_by_role('button',name='Open book',exact=True).click();papercheck(p,paper,2,1)
  design.click();expect(chooser).to_have_count(0);paper.scroll_into_view_if_needed();p.screenshot(path=str(OUT/f'{engine}-{w}-selected-paper-dark.png'))
  # Same renderer & persisted record in full-size Preview / Print. No duplicates.
  btn(p,'Preview & print').click();expect(p.locator('.preview-design')).to_have_count(1)
  full=p.locator('.preview-layout>article');papercheck(p,full,2,1)
  p.locator('.preview-design').click();expect(p.locator('#preview-design-options')).to_be_visible()
  p.locator('#preview-design-options').get_by_role('button',name='Olive branch',exact=True).click();papercheck(p,full,4,1)
  p.locator('.preview-design').click()
  if engine=='chromium' and w==1366:
   pdf=OUT/'selected-olive-handout.pdf';p.pdf(path=str(pdf),format='A4',print_background=True);assert 'QA design selector program' in subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
  p.wait_for_timeout(500)
  data=get_state(p);assert data['list'][0]['paperStyle']=={'frame':4,'mark':1},data['list'][0]['paperStyle']
  btn(p,'Back').click();route(p,'Programs',w)
  p.locator('.wp-title').filter(has_text='QA design selector program').click()
  paper=aside.locator('article');papercheck(p,paper,4,1)
  expect(toolbar.get_by_role('button',name='Design',exact=True)).to_have_count(1)
  p.wait_for_timeout(250)
  assert not errors,errors
  c.close();b.close()
  results.append({'engine':engine,'width':w,'persisted':True,'all_three_modes':True,'all_options':True,'no_duplicates':True});print('PASS',results[-1],flush=True)
(OUT/'result.json').write_text(json.dumps(results,indent=2))
