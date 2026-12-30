"""Compact header design review. All records and share links synthetic, localhost only."""
import base64,gzip,json,math,pathlib,re,subprocess,threading,xml.etree.ElementTree as ET
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent;OUT=R/'proof';OUT.mkdir(exist_ok=True);state={'base':True}
OLD=json.loads((R/'base/candidate/ward-release.json').read_text())['revision'];NEW=json.loads((R/'candidate/ward-release.json').read_text())['revision']
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('base/candidate' if state['base'] else 'candidate')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':350,'checkedAt':'2026-12-30T01:20:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8892),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8892'
def shared(doc):return origin+'/#program-v1='+base64.urlsafe_b64encode(gzip.compress(json.dumps(doc,ensure_ascii=False).encode())).decode().rstrip('=')
title='Sacrament Meeting';church='The Church of Jesus Christ of Latter-day Saints'
short={'l':0,'title':title,'meta':'Sample Ward · Example Stake · 3 January 2027 · 09:00','script':False,'paperInfo':{'ward':'Sample Ward','stake':'Example Stake','details':'Sunday, 3 January 2027 · 09:00'},'paperStyle':{'frame':7,'mark':1,'header':1,'columns':1,'typography':0},'rows':[['Presiding','Bishop Sample'],['Opening hymn','#2 · The Spirit of God'],['Opening prayer','Sister Sample'],['Closing prayer','Brother Sample']]}
legacy={**short,'paperStyle':{'frame':2,'mark':1},'title':'Legacy original program'}
def context(browser,w,h):
 c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block',reduced_motion='reduce')
 c.route(re.compile(r'^https?://(?!127\.0\.0\.1:8892(?:/|$))'),lambda r:r.abort())
 return c
def open_shared(p,doc):
 p.goto('about:blank');p.goto(shared(doc));a=p.locator('article.sharedPaper');expect(a).to_be_visible(timeout=30000)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
 expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',OLD if state['base'] else NEW)
 p.evaluate('document.fonts.ready');return a
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()

def fixture(p):
 p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();p.get_by_label('Title',exact=True).fill('Synthetic privacy program');p.get_by_role('button',name='Back',exact=True).click()
 p.evaluate("""async()=>{let db=await new Promise((ok,bad)=>{let r=indexedDB.open('ward-planner');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});await new Promise((ok,bad)=>{let tx=db.transaction('state','readwrite'),s=tx.objectStore('state'),r=s.get(1);r.onsuccess=()=>{let v=r.result,i=v.list.find(x=>x.title==='Synthetic privacy program');if(!i){bad(Error('fixture missing'));return}i.ward='Sample Ward';i.stake='Example Stake';i.paperStyle={frame:7,mark:1,header:5,columns:2,typography:2};let speaker=i.items.find(x=>x.k===7);if(!speaker){bad(Error('speaker fixture missing'));return}const make=(id,name,pub,hidden,notes)=>({...structuredClone(speaker),id,name,public:pub,hidden,notes});i.items=[make('public','PUBLIC_SPEAKER',true,false,'PRIVATE_NOTE_PUBLIC'),make('internal','INTERNAL_ONLY',false,false,'PRIVATE_NOTE_INTERNAL'),make('hidden','HIDDEN_ONLY',true,true,'HIDDEN_NOTE')];s.put(v)};tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}""")
 p.reload(wait_until='domcontentloaded');expect(p.locator('#root .hero')).to_be_visible();nav(p,'Programs');p.locator('.wp-entry').filter(has_text='Synthetic privacy program').locator('.wp-title').click()
def assert_public(a):
 expect(a).to_contain_text('PUBLIC_SPEAKER')
 for marker in ['PRIVATE_NOTE_PUBLIC','PRIVATE_NOTE_INTERNAL','INTERNAL_ONLY','HIDDEN_ONLY','HIDDEN_NOTE']:expect(a).not_to_contain_text(marker)
def preview(p,w):
 if w<680:p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click()
 else:p.locator('.ward-desktop-preview').click()
def mode(p,n):p.locator('.preview-mode-tabs').get_by_role('button',name=n,exact=True).click()
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel="chrome",headless=True,args=['--no-sandbox']);state['base']=False
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  c=context(browser,w,h);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(origin);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
  if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
  fixture(p)
  if w>=680:
   modes=p.locator('.program-view-toolbar .tabs button');expect(modes).to_have_count(2);assert modes.all_text_contents()==['Script','Program'];modes.get_by_text('Program',exact=True).click();assert_public(p.locator('.columns aside article'))
  preview(p,w);modes=p.locator('.preview-mode-tabs button');expect(modes).to_have_count(2);assert modes.all_text_contents()==['Script','Program'];expect(modes.last).to_have_attribute('aria-pressed','true')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  a=p.locator('.preview-layout article[data-ward-handout]');assert_public(a)
  p.screenshot(path=str(OUT/f'program-{w}.png'),full_page=True)
  p.get_by_role('button',name='Fullscreen program',exact=True).click();expect(p.locator('dialog.ward-fullscreen-handout')).to_be_visible();assert_public(p.locator('dialog.ward-fullscreen-handout article'));p.keyboard.press('Escape')
  mode(p,'Script');a=p.locator('.preview-layout > article');expect(a).to_contain_text('INTERNAL_ONLY');expect(a).to_contain_text('PRIVATE_NOTE_PUBLIC');expect(a).not_to_contain_text('HIDDEN_ONLY')
  p.screenshot(path=str(OUT/f'script-{w}.png'),full_page=True)
  p.locator('.ward-script-fullscreen-trigger').click();expect(p.locator('dialog.ward-script-reader')).to_contain_text('PRIVATE_NOTE_INTERNAL');p.keyboard.press('Escape')
  mode(p,'Program');assert_public(p.locator('.preview-layout article[data-ward-handout]'))
  p.locator('.preview-layout .preview-share').click();d=p.locator('dialog.share');expect(d.get_by_role('button',name='Program',exact=True)).to_have_attribute('aria-pressed','true');button=d.get_by_role('button',name='PDF',exact=True);expect(button).to_be_enabled(timeout=30000)
  with p.expect_download() as dl:button.click()
  f=OUT/f'program-{w}.pdf';dl.value.save_as(str(f));txt=subprocess.run(['pdftotext',str(f),'-'],capture_output=True,text=True,check=True).stdout
  assert 'PUBLIC_SPEAKER' in txt and all(x not in txt for x in ['PRIVATE_NOTE_PUBLIC','PRIVATE_NOTE_INTERNAL','INTERNAL_ONLY','HIDDEN_ONLY','HIDDEN_NOTE']),txt
  d.get_by_role('button',name='Close',exact=True).click()
  # Conduct remains private and still offers the distinct internal view, not a third Preview tab.
  p.get_by_role('button',name='Conduct',exact=True).click();m=p.locator('.live .tabs button');expect(m).to_have_count(2);assert m.all_text_contents()==['Script','Internal agenda'];m.last.click();expect(p.locator('.live article')).to_contain_text('INTERNAL_ONLY');expect(p.locator('.live article')).to_contain_text('PRIVATE_NOTE_INTERNAL');expect(p.locator('.live article')).not_to_contain_text('HIDDEN_ONLY')
  assert not errors,errors;c.close()
  print('PASS',w,h,'two Preview modes, preserved internal agenda, private marker isolation, fullscreen, PDF',flush=True)
 # Previous portable share link schema and Original render still read.
 c=context(browser,390,844);p=c.new_page();a=open_shared(p,legacy);expect(a).to_contain_text('Legacy original program');expect(a).to_contain_text('Bishop Sample');expect(p.get_by_role('button',name='Fullscreen program',exact=True)).to_be_visible();c.close();browser.close()
server.shutdown()
