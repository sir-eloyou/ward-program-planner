"""Actual combined product theme verification with synthetic local records (no external data)."""
import json,pathlib,threading,re,urllib.parse,subprocess,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path('ward-central-bikol-review');P=R/'public';OUT=R/'theme-evidence';OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(P),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path.startswith('/api/apk-download-count'):
   data=b'{"status":"ok","counts":[{"tag":"v0.2.10-rn-preview.1","downloads":12}]}';self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8812),H);threading.Thread(target=server.serve_forever,daemon=True).start();O='http://127.0.0.1:8812'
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
results=[]
with sync_playwright() as pw:
 engines=[('chromium',320,740),('chromium',390,844),('chromium',768,1024),('chromium',844,390),('chromium',1024,768),('chromium',1366,900),('webkit',390,844),('webkit',768,1024),('webkit',1024,768),('webkit',1366,900)]
 if os.environ.get('LOCAL_CHROME'):engines=[('chromium',390,844)]
 for engine,w,h in engines:
  b=pw.chromium.launch(executable_path=os.environ.get('LOCAL_CHROME'),args=['--no-sandbox']) if engine=='chromium' else pw.webkit.launch()
  c=b.new_context(viewport={'width':w,'height':h},service_workers='block',color_scheme='light',accept_downloads=True)
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((O,'data:','blob:')) else r.abort())
  p=c.new_page();p.set_default_timeout(16000);errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.goto(O);ready(p);mode(p,'light');hero(p,'light');snap(p,f'{engine}-{w}-light-dashboard');p.locator('.hero').screenshot(path=str(OUT/f'{engine}-{w}-light-hero.png'));p.locator('.hero > button').click();expect(p.locator('.hero')).to_have_count(0);expect(p.get_by_role('heading',name='Templates',exact=True)).to_be_visible();route(p,'Dashboard',w)
  route(p,'Settings',w);expect(p.locator('.ward-appearance-card')).to_be_visible();choose(p,'Dark');mode(p,'dark');assert p.evaluate("localStorage.getItem('ward-appearance-v1')")=='dark';snap(p,f'{engine}-{w}-dark-settings')
  route(p,'Dashboard',w);hero(p,'dark');assert rgb(p,p.locator('body'),'backgroundColor')=='rgb(20, 35, 54)';snap(p,f'{engine}-{w}-dark-dashboard');p.locator('.hero').screenshot(path=str(OUT/f'{engine}-{w}-dark-hero.png'));p.locator('.hero > button').click();expect(p.locator('.hero')).to_have_count(0);expect(p.get_by_role('heading',name='Templates',exact=True)).to_be_visible();route(p,'Dashboard',w);overflow(p)
  footer=p.locator('#root footer > .planner-footer-contact');expect(footer.get_by_role('link',name='angelobcaringal@gmail.com',exact=True)).to_have_attribute('href','mailto:angelobcaringal@gmail.com');expect(footer.get_by_role('link',name='GitHub project repository',exact=True)).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner');expect(footer.locator('.apk-download')).to_have_attribute('href',re.compile('Ward-Planner-v0.2.10.apk'))
  for link in [footer.get_by_role('link',name='angelobcaringal@gmail.com',exact=True),footer.get_by_role('link',name='GitHub project repository',exact=True)]:
   dim=link.bounding_box();assert dim['width']>=44 and dim['height']>=44
  if w in [320,390,768]:
   for locale in ['Tagalog','Cebuano','Bikol (Bicolano)','English']:
    p.locator('.languageToggle').click();p.get_by_role('menuitemradio',name=locale,exact=True).click();mode(p,'dark');hero(p,'dark');overflow(p)
  p.reload(wait_until='domcontentloaded');ready(p);mode(p,'dark');hero(p,'dark')
  # Manual Light overrides OS, System follows live OS changes and persists.
  route(p,'Settings',w);choose(p,'Light');mode(p,'light');p.emulate_media(color_scheme='dark');mode(p,'light')
  choose(p,'System');mode(p,'dark');p.emulate_media(color_scheme='light');mode(p,'light');p.emulate_media(color_scheme='dark');mode(p,'dark');choose(p,'Dark')
  route(p,'Dashboard',w);btn(p,'Sacrament Meeting').click();p.get_by_label('Title',exact=True).fill('QA Theme program')
  input=p.get_by_label('Title',exact=True);assert contrast(rgb(p,input),rgb(p,input,'backgroundColor'))>=4.5;snap(p,f'{engine}-{w}-dark-edit')
  inline=p.locator('.columns aside article').first;expect(inline).to_be_visible();assert rgb(p,inline,'backgroundColor')=='rgb(255, 255, 255)'
  selected_date=p.get_by_label('Date',exact=True).input_value()
  opening=p.locator('summary').filter(has_text=re.compile('Opening hymn',re.I)).first;opening.click();picker=p.locator('.compact-hymn-picker:visible').first;expect(picker).to_be_visible();picker.get_by_role('searchbox').fill('Spirit');expect(picker.locator('.hymn-floating-results')).to_be_visible();popup=picker.locator('.hymn-floating-results');assert contrast(rgb(p,popup),rgb(p,popup,'backgroundColor'))>=4.5;snap(p,f'{engine}-{w}-dark-hymn',picker);picker.get_by_role('searchbox').press('Escape')
  btn(p,'Back').click();route(p,'Programs',w);expect(p.locator('.wp-entry').filter(has_text='QA Theme program')).to_be_visible()
  day=p.locator('.wp-day b').first;assert contrast(rgb(p,day),rgb(p,p.locator('.wp-day').first,'backgroundColor'))>=4.5
  snap(p,f'{engine}-{w}-dark-list');btn(p,'Grid').click();snap(p,f'{engine}-{w}-dark-grid')
  btn(p,'Calendar').click();expect(p.locator('.wp-calendar')).to_be_visible();p.get_by_label('Date',exact=True).fill(selected_date);expect(p.locator('.wp-agenda')).to_contain_text('QA Theme program');snap(p,f'{engine}-{w}-dark-calendar')
  btn(p,'List').click();btn(p,'Members').click();directory=p.locator('.compact-directory');expect(directory).to_be_visible();directory.locator('.directory-search input').fill('QA Ada');directory.locator('.directory-search input').press('Enter');expect(directory.locator('.directory-row')).to_contain_text('QA Ada');snap(p,f'{engine}-{w}-dark-members',directory);btn(p,'Members').click();p.locator('.wp-entry').filter(has_text='QA Theme program').locator('.wp-title').click()
  # Explicit Preview from existing editor is a distinct reading route.
  btn(p,'Preview & print').click();expect(p.locator('.preview-layout>article')).to_be_visible();paper=p.locator('.preview-layout>article')
  assert rgb(p,paper,'backgroundColor')=='rgb(255, 255, 255)' and contrast(rgb(p,paper),rgb(p,paper,'backgroundColor'))>=4.5
  btn(p,'Handout').click();expect(paper).to_be_visible();assert rgb(p,paper,'backgroundColor')=='rgb(255, 255, 255)'
  assert p.locator('.preview-toolbar select').first.evaluate("el=>getComputedStyle(el).backgroundImage==='none'")
  snap(p,f'{engine}-{w}-dark-preview')
  btn(p,'Share').click();expect(p.locator('dialog.share')).to_be_visible();snap(p,f'{engine}-{w}-dark-share')
  if engine=='chromium' and w==390:
   with p.expect_download(timeout=20000) as d:btn(p,'PDF').click()
   pdf=OUT/'dark-handout.pdf';d.value.save_as(str(pdf));assert 'QA Theme program' in subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
  btn(p,'Close').click()
  p.emulate_media(media='print');assert rgb(p,p.locator('body'),'backgroundColor')=='rgb(255, 255, 255)';p.emulate_media(media='screen')
  # Conduct starts in current appearance but keeps its existing explicit reading-mode toggle.
  btn(p,'Back').click();btn(p,'Conduct').click();live=p.locator('.live');expect(live).to_be_visible();expect(live).to_have_class(re.compile('night'))
  toggle=p.get_by_role('button',name='Toggle Conduct reading appearance');expect(toggle).to_have_attribute('aria-pressed','true');toggle.click();expect(live).not_to_have_class(re.compile('night'));toggle.click();expect(live).to_have_class(re.compile('night'));snap(p,f'{engine}-{w}-dark-conduct')
  btn(p,'Edit').click();btn(p,'Back').click();route(p,'Settings',w);choose(p,'Light');mode(p,'light');route(p,'Programs',w);expect(p.locator('.wp-entry').filter(has_text='QA Theme program')).to_be_visible()
  overflow(p);assert not errs,errs
  results.append({'engine':engine,'width':w,'themeModes':'light/dark/system + persistence + OS changes','hero':'fullbleed light unchanged, dark trace','paper':'white','conduct':'independent local reading toggle','data':'saved synthetic program preserved'});print('PASS',results[-1],flush=True)
  c.close();b.close()
(OUT/'theme-results.json').write_text(json.dumps(results,indent=2));server.shutdown()
