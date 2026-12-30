"""Actual web preview / print parity for exact current app. Synthetic data; no external network."""
import base64,gzip,json,pathlib,re,subprocess,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent;OUT=R/'proof';OUT.mkdir(exist_ok=True);state={'base':True}
# Test file can live at repo root or the review directory.
if not (R/'base/candidate').exists():R=pathlib.Path.cwd();OUT=R/'parity-evidence';OUT.mkdir(exist_ok=True)
OLD=json.loads((R/'base/candidate/ward-release.json').read_text())['revision'];NEW=json.loads((R/'candidate/ward-release.json').read_text())['revision']
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('base/candidate' if state['base'] else 'candidate')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':373,'checkedAt':'2026-12-30T02:45:19.522Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8895),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8895'
def context(browser,w,h):
 c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block',reduced_motion='reduce')
 c.route(re.compile(r'^https?://(?!127\.0\.0\.1:8895(?:/|$))'),lambda r:r.abort())
 return c
def shared(doc):return origin+'/#program-v1='+base64.urlsafe_b64encode(gzip.compress(json.dumps(doc,ensure_ascii=False).encode())).decode().rstrip('=')
doc={'l':0,'title':'Sacrament Meeting','meta':'Sample Branch · Example Stake · Sunday 3 January 2027 · 09:00','script':False,'paperInfo':{'ward':'Maple Valley Example Branch','stake':'Cedar Mountain Example Stake','details':'Sunday, 3 January 2027 · 09:00'},'paperStyle':{'frame':7,'mark':1,'header':4,'columns':1,'typography':0},'rows':[['Presiding','Synthetic leader'],['Opening hymn','#2 · The Spirit of God'],['Speaker','Synthetic speaker'],['Closing prayer','Synthetic member']]}
def open_shared(p,head,typ):
 p.goto('about:blank');p.goto(shared({**doc,'paperStyle':{**doc['paperStyle'],'header':head,'typography':typ}}))
 a=p.locator('article.sharedPaper');expect(a).to_be_visible(timeout=30000);expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',OLD if state['base'] else NEW);p.evaluate('document.fonts.ready');return a
def layout(p,a,head,half,expected):
 h=a.locator('.paper-heading');expect(h).to_have_count(1);expect(h.locator('.paper-church-name')).to_have_attribute('aria-label','The Church of Jesus Christ of Latter-day Saints');expect(h.locator('.paper-church-line')).to_have_count(3)
 if head not in (4,5):return
 parent=h.locator('.paper-head-split' if head==4 else '.paper-head-first');expect(parent).to_have_css('display',expected)
 items=parent.locator(':scope > div');expect(items).to_have_count(2)
 first,second=items.nth(0).bounding_box(),items.nth(1).bounding_box()
 if expected=='grid':
  assert first['x']+first['width']<=second['x']+2,(head,half,expected,first,second)
  assert min(first['y']+first['height'],second['y']+second['height'])>=max(first['y'],second['y'])-2,(head,half,first,second)
 else:
  assert first['y']+first['height']<=second['y']+2,(head,half,expected,first,second)
 assert a.evaluate('(el)=>el.scrollWidth<=el.clientWidth+2')
 assert h.evaluate("""e=>{let r=e.getBoundingClientRect();return [...e.querySelectorAll('.paper-church-line,.paper-ward-name,.paper-stake-name,.paper-actual-title,.paper-date-meta,.churchSymbol')].filter(x=>x.getBoundingClientRect().width>0).every(x=>{let b=x.getBoundingClientRect();return b.left>=r.left-2&&b.right<=r.right+2&&b.top>=r.top-2&&b.bottom<=r.bottom+2&&x.scrollWidth<=x.clientWidth+2})}""")
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def local(p,w):
 p.goto('about:blank');p.goto(origin);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
 p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click()
 p.get_by_label('Title',exact=True).fill('Synthetic parity program')
 p.get_by_role('button',name='Back',exact=True).click()
 p.evaluate("""async()=>{let db=await new Promise((ok,bad)=>{let r=indexedDB.open('ward-planner');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});await new Promise((ok,bad)=>{let tx=db.transaction('state','readwrite'),s=tx.objectStore('state'),r=s.get(1);r.onsuccess=()=>{let v=r.result,i=v.list.find(x=>x.title==='Synthetic parity program');i.ward='Maple Valley Example Branch';i.stake='Cedar Mountain Example Stake';i.paperStyle={frame:7,mark:1,header:4,columns:1,typography:0};let speaker=i.items.find(x=>x.k===7);i.items=Array.from({length:60},(_,n)=>({...structuredClone(speaker),id:'public-fixture-'+n,name:'SYNTHETIC_PUBLIC_'+String(n).padStart(2,'0')+' José María Peña',public:true,hidden:false,notes:'PRIVATE_NOTE_EXCLUDE'}));s.put(v)};tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}""")
 p.reload(wait_until='domcontentloaded');expect(p.locator('#root .hero')).to_be_visible();nav(p,'Programs');p.locator('.wp-entry').filter(has_text='Synthetic parity program').locator('.wp-title').click()
 if w<680:p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click()
 else:p.locator('.ward-desktop-preview').click()
 return p.locator('.preview-layout article[data-ward-handout]')
def choose(p,n):
 p.locator('.preview-layout .preview-design').click();picker=p.locator('.preview-layout .ward-compact-picker');expect(picker).to_be_visible()
 picker.get_by_role('tab',name='Header').click();picker.get_by_role('button',name=n,exact=False).click()
 p.locator('.preview-layout .preview-design').click()
def print_pdf(p,path):
 p.emulate_media(media='print');p.pdf(path=str(path),format='A4',print_background=True,prefer_css_page_size=True);p.emulate_media(media='screen')
 txt=subprocess.run(['pdftotext',str(path),'-'],capture_output=True,text=True,check=True).stdout
 assert 'SYNTHETIC_PUBLIC' in txt and 'PRIVATE_NOTE_EXCLUDE' not in txt,txt
 subprocess.run(['pdftoppm','-f','1','-singlefile','-scale-to','1000','-png',str(path),str(path.with_suffix(''))],check=True,capture_output=True)

types=['Classic Serif','Modern Sans','Editorial','Elegant Garamond','Classic Baskerville','Geometric Montserrat']
families={3:'WardElegant',4:'WardReadable',5:'WardGeometric'}
bodyfamilies={3:'Source Sans 3 Variable',4:'WardReadable',5:'WardGeometric'}
weights={3:'600',4:'700',5:'700'}
headers=['Reverent Classic','Modern Ward','Quiet Editorial','Compact Program','Program First']
def font_check(p,a,t):
 title=a.locator('.paper-church-line.line-2')
 if t>=3:
  expect(title).to_have_css('font-weight',weights[t]);assert families[t] in title.evaluate('(e)=>getComputedStyle(e).fontFamily')
  assert bodyfamilies[t] in a.locator('.ward-paper-body').evaluate('(e)=>getComputedStyle(e).fontFamily')
  assert p.evaluate('(f)=>document.fonts.check("'+weights[t]+' 20px "+f)',families[t]),families[t]
  assert p.evaluate('(f)=>[...document.fonts].some(x=>x.family===f&&x.status==="loaded")',families[t])
def open_type(p,t):
 picker=p.locator('.preview-layout .ward-compact-picker');expect(picker).to_be_visible();picker.get_by_role('tab',name='Type').click()
 expect(picker.locator('.paper-picker-grid button')).to_have_count(6)
 picker.get_by_role('button',name=types[t],exact=False).click()
 expect(picker.get_by_role('button',name=types[t],exact=False)).to_have_attribute('aria-pressed','true')
def assert_pdf(path,t):
 txt=subprocess.run(['pdftotext',str(path),'-'],capture_output=True,text=True,check=True).stdout
 assert all('SYNTHETIC_PUBLIC_'+str(i).zfill(2) in txt for i in range(60)) and 'PRIVATE_NOTE_EXCLUDE' not in txt,txt
 fonts=subprocess.run(['pdffonts',str(path)],capture_output=True,text=True,check=True).stdout
 assert families[t] in fonts,fonts
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox']);stats=[]
 state['base']=False
 for w,h in [(320,760),(390,844),(768,1024),(1280,900)]:
  c=context(browser,w,h);p=c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
  for head in range(1,6):
   for t in range(6):
    a=open_shared(p,head,t);font_check(p,a,t)
    layout(p,a,head,False,'grid')
    assert a.evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
    stats.append([w,head,t])
  a=local(p,w)
  p.locator('.preview-layout .preview-design').click()
  for t in range(6):
   open_type(p,t);p.evaluate('document.fonts.ready');font_check(p,a,t)
  for head in (4,5):
   picker=p.locator('.preview-layout .ward-compact-picker');picker.get_by_role('tab',name='Header').click();picker.get_by_role('button',name=headers[head-1],exact=False).click()
   for t in range(3,6):
    open_type(p,t);p.evaluate('document.fonts.ready');p.locator('.preview-half input').uncheck();layout(p,a,head,False,'grid');p.locator('.preview-half input').check();layout(p,a,head,True,'block');font_check(p,a,t);p.locator('.preview-half input').uncheck()
  if w in (390,768):
   p.screenshot(path=str(OUT/f'font-picker-{w}.png'),full_page=True)
  # Design hidden from Script, including expanded paper controls; other functionality stays.
  p.locator('.preview-mode-tabs').get_by_role('button',name='Script',exact=True).click()
  expect(p.locator('.preview-layout .preview-design')).to_have_count(0)
  expect(p.locator('.preview-layout .ward-compact-picker')).to_have_count(0)
  expect(p.locator('.preview-layout .preview-share')).to_be_visible()
  expect(p.locator('.preview-layout').get_by_role('button',name='Print / PDF',exact=True)).to_be_visible()
  expect(p.locator('.ward-script-fullscreen-trigger')).to_be_visible()
  if w in (390,768):p.screenshot(path=str(OUT/f'script-no-design-{w}.png'),full_page=True)
  p.locator('.preview-mode-tabs').get_by_role('button',name='Program',exact=True).click();expect(p.locator('.preview-layout .preview-design')).to_be_visible()
  expect(p.locator('.preview-layout .ward-compact-picker')).to_be_visible();assert 'Geometric Montserrat' in p.locator('.preview-layout .paper-live-choice').inner_text()
  # Program state persists after sheet switch. Exercise actual generated PDFs for new fonts.
  if w==390:
   for head in range(1,6):
    picker=p.locator('.preview-layout .ward-compact-picker');picker.get_by_role('tab',name='Header').click();picker.get_by_role('button',name=headers[head-1],exact=False).click()
    for t in range(3,6):
     open_type(p,t);p.evaluate('document.fonts.ready');font_check(p,a,t)
     if head==1:
      a.screenshot(path=str(OUT/f'actual-type-{t}.png'))
     p.locator('.preview-layout .preview-share').click();b=p.locator('dialog.share').get_by_role('button',name='PDF',exact=True);expect(b).to_be_enabled(timeout=30000)
     with p.expect_download() as dl:b.click()
     pdf=OUT/f'actual-generated-{head}-{t}.pdf';dl.value.save_as(str(pdf));assert_pdf(pdf,t)
     p.locator('dialog.share').get_by_role('button',name='Close',exact=True).click()
  assert not errs,errs;c.close();print('PASS',w,'all 6 types / 5 headers shared, local selection and Script switch',flush=True)
 browser.close();server.shutdown()
assert len(stats)==120
(OUT/'typeface-checks.json').write_text(json.dumps({'shared_cases':stats,'downloaded_pdf_cases':15,'script_tab_viewports':4}))
