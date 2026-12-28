"""Local-only browser QA for exact pinned production dashboard plus CSS-only review."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import threading,json,re
from PIL import Image
from playwright.sync_api import sync_playwright,expect
R=Path('ward-complete-web-review');E=R/'evidence';E.mkdir(exist_ok=True)
def server(directory,port):
 class H(SimpleHTTPRequestHandler):
  def __init__(self,*a,**kw):super().__init__(*a,directory=str(directory),**kw)
  def log_message(self,*a):pass
  def do_GET(self):
   if self.path.startswith('/api/apk-download-count'):
    body=b'{"status":"ok","counts":[]}';self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body);return
   return super().do_GET()
 s=ThreadingHTTPServer(('127.0.0.1',port),H);threading.Thread(target=s.serve_forever,daemon=True).start();return f'http://127.0.0.1:{port}'
old=server(R/'before',8790);new=server(R/'after',8791)
def btn(p,name):return p.get_by_role('button',name=name,exact=True).first
def start(p,url):
 p.goto(url);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 advisory=p.locator('dialog.planner-advisory[open]')
 expect(advisory).to_be_visible(timeout=15000)
 expect(btn(p,'Got it')).to_be_visible();btn(p,'Got it').click();expect(advisory).to_have_count(0)
 p.evaluate('document.fonts.ready')
 expect(p.locator('#root .hero')).to_be_visible()
def check(p):
 return p.locator('#root .hero').evaluate("""e=>{
 const a=getComputedStyle(e,'::after'), h=e.getBoundingClientRect(), b=e.querySelector('button').getBoundingClientRect(),
 st=getComputedStyle(e), title=e.querySelector('h1').getBoundingClientRect(), desc=e.querySelector(':scope > div').getBoundingClientRect();
 return {w:h.width,h:h.height,bottom:h.bottom,artWidth:parseFloat(a.width),artHeight:parseFloat(a.height),image:a.backgroundImage,artEnd:h.bottom-parseFloat(st.borderBottomWidth),buttonBottom:b.bottom,buttonLeft:b.left,buttonRight:b.right,titleRight:title.right,descBottom:desc.bottom,overflow:document.documentElement.scrollWidth,viewport:innerWidth,padding:[st.paddingLeft,st.paddingBottom,st.paddingRight],clip:st.overflow};
 }""")
proof=[]
with sync_playwright() as pw:
 for engine,browser in [('chromium',pw.chromium.launch(args=['--no-sandbox'])),('webkit',pw.webkit.launch())]:
  for w,h in [(320,740),(390,844),(768,1024),(844,390),(1024,768),(1366,900)]:
   for mode,url in [('before',old),('after',new)]:
    c=browser.new_context(viewport={'width':w,'height':h},service_workers='block')
    c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) or r.request.url.startswith(('data:','blob:')) else r.abort())
    p=c.new_page();p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    start(p,url)
    hero=p.locator('#root .hero');p.screenshot(path=str(E/f'{engine}-{w}x{h}-{mode}-viewport.png'))
    hero.screenshot(path=str(E/f'{engine}-{w}x{h}-{mode}-full-hero.png'))
    if mode=='after':
     s=check(p);print(engine,w,h,s,flush=True)
     assert 'valley-complete-91c09e6b2ea1.webp' in s['image'],s
     assert abs(s['artWidth']-s['w'])<2,s
     assert abs(s['artHeight']-s['artWidth']*778/1372)<2,s
     assert s['padding']==['0px','0px','0px'] and s['clip']=='hidden',s
     beforeArt=s['artEnd']-s['artHeight'];assert max(s['buttonBottom'],s['descBottom'])<=beforeArt+2,s
     assert s['overflow']<=s['viewport']+2,s
     assert s['buttonLeft']>=0 and s['buttonRight']<=w+1,s
     # Make sure the actual URL is decodable, dimensions match and full mask is present.
     a=p.evaluate("""async()=>{const i=new Image();i.src='/assets/valley-complete-91c09e6b2ea1.webp';await i.decode();return [i.naturalWidth,i.naturalHeight]}""")
     assert a==[1372,778],a
     im=Image.open(E/f'{engine}-{w}x{h}-{mode}-full-hero.png');aw=im.width;ay=im.height-round(aw*778/1372)
     im.crop((round(aw*1160/1372),max(0,ay),aw,ay+round(aw*160/1372))).save(E/f'{engine}-{w}x{h}-canopy-closeup.png')
     proof.append({'engine':engine,'viewport':[w,h],**s})
     if w in [320,390,768]:
      for loc in ['Tagalog','Cebuano','Bikol (Bicolano)','English']:
       p.locator('.languageToggle').click();p.get_by_role('menuitemradio',name=loc,exact=True).click()
       s=check(p);assert s['overflow']<=w+2 and s['buttonRight']<=w+1 and s['buttonBottom']<=s['artEnd']-s['artHeight']+2,s
       hero.screenshot(path=str(E/f'{engine}-{w}-locale-{re.sub(r"[^A-Za-z]+","-",loc)}.png'))
     btn(p,'New program').click();expect(btn(p,'Sacrament Meeting')).to_be_visible()
     assert not errors,errors
    c.close()
  browser.close()
 # Actual offline cache: new version precaches exact transparent derivative.
 browser=pw.chromium.launch(args=['--no-sandbox']);c=browser.new_context(viewport={'width':390,'height':844})
 p=c.new_page();start(p,new);p.evaluate('navigator.serviceWorker.ready');p.wait_for_function('!!navigator.serviceWorker.controller',timeout=25000)
 cached=p.evaluate("""async()=>{const c=await caches.open('ward-complete-outline-review-20261228');return !!await c.match('/assets/valley-complete-91c09e6b2ea1.webp')}""")
 assert cached,'new painted asset missing from offline version cache'
 c.set_offline(True);p.reload();expect(p.locator('#root .hero')).to_be_visible(timeout=20000);assert 'valley-complete' in check(p)['image'];p.locator('#root .hero').screenshot(path=str(E/'offline-390-full-hero.png'));browser.close()
(E/'geometry.json').write_text(json.dumps(proof,indent=2))
print('PASS actual Chromium/WebKit responsive painted ridge, left/right full width, exact aspect, four locales, New program, no horizontal overflow, offline cache',flush=True)
