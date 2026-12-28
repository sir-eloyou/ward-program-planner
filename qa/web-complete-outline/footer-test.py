"""Local before/after centered stacked contact-footer proof; no external navigation."""
import os,json,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
BEFORE=Path(os.environ['WARD_WEB_BEFORE']);AFTER=Path(os.environ['WARD_WEB_AFTER'])
E=Path(os.environ.get('WARD_FOOTER_EVIDENCE','ward-compact-footer-evidence'));E.mkdir(exist_ok=True)
def serve(directory,port):
 class H(SimpleHTTPRequestHandler):
  def __init__(self,*a,**kw):super().__init__(*a,directory=str(directory),**kw)
  def log_message(self,*args):pass
  def do_GET(self):
   if self.path.startswith('/api/apk-download-count'):
    data=b'{"status":"ok","counts":[]}';self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data);return
   return super().do_GET()
 server=ThreadingHTTPServer(('127.0.0.1',port),H);threading.Thread(target=server.serve_forever,daemon=True).start()
 return f'http://127.0.0.1:{port}'
urls={'before':serve(BEFORE,8810),'after':serve(AFTER,8811)}
def metric(p):
 return p.locator('#root footer > .planner-footer-contact').evaluate("""e=>{
 const a=e.querySelector(':scope > div > a[href^="mailto:"]'),g=e.querySelector(':scope > a[href="https://github.com/sir-eloyou/ward-program-planner"]'),d=e.querySelector(':scope > #android-download'),b=d.querySelector('.apk-download'),privacy=e.querySelector(':scope > div:first-child'),credit=e.querySelector(':scope > strong');
 const rect=x=>{const r=x.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
 const style=x=>{const s=getComputedStyle(x);return {font:s.fontSize,display:s.display,mask:getComputedStyle(x,'::before').maskImage||getComputedStyle(x,'::before').webkitMaskImage}};
 return {viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,footer:rect(e),privacy:rect(privacy),credit:rect(credit),mail:rect(a),git:rect(g),apk:rect(b),section:rect(d),mailHref:a.getAttribute('href'),gitHref:g.getAttribute('href'),gitTarget:g.getAttribute('target'),gitRel:g.getAttribute('rel'),apkHref:b.getAttribute('href'),apkText:d.innerText,mailStyle:style(a),gitStyle:style(g),creditText:credit.textContent,privacyText:privacy.textContent}
 }""")
proof=[]
with sync_playwright() as pw:
 for eng,browser in [('chromium',pw.chromium.launch(args=['--no-sandbox'])),('webkit',pw.webkit.launch())]:
  for w,h in [(320,740),(390,844),(768,1024),(844,390),(1366,900)]:
   m={}
   for mode,url in urls.items():
    c=browser.new_context(viewport={'width':w,'height':h},service_workers='block')
    c.route('**/*',lambda req:req.continue_() if req.request.url.startswith(url) or req.request.url.startswith(('data:','blob:')) else req.abort())
    p=c.new_page();p.goto(url);p.set_default_timeout(15000)
    advisory=p.locator('dialog.planner-advisory[open]');expect(advisory).to_be_visible(timeout=20000)
    p.get_by_role('button',name='Got it',exact=True).click();expect(advisory).to_have_count(0)
    f=p.locator('#root footer > .planner-footer-contact');expect(f).to_be_visible();f.scroll_into_view_if_needed()
    p.evaluate('document.fonts.ready')
    expect(f.get_by_role('link',name='angelobcaringal@gmail.com',exact=True)).to_have_count(1)
    expect(f.get_by_role('link',name='GitHub project repository',exact=True)).to_have_count(1)
    # Wait until the existing APK enhancer is mounted; no real API traffic.
    expect(f.locator('#android-download .apk-download')).to_contain_text('Download Android app')
    p.wait_for_timeout(600)
    m[mode]=metric(p);f.screenshot(path=str(E/f'{eng}-{w}x{h}-{mode}-footer.png'))
    c.close()
   a,b=m['after'],m['before']
   assert a['mailHref']==b['mailHref']=='mailto:angelobcaringal@gmail.com'
   assert a['gitHref']==b['gitHref']=='https://github.com/sir-eloyou/ward-program-planner'
   assert a['gitTarget']==b['gitTarget'] and a['gitRel']==b['gitRel']
   assert 'v0.2.9-rn-preview.1' in a['apkHref'],a['apkHref']
   assert a['apkHref']==b['apkHref'] and a['apkText']==b['apkText'],(a['apkText'],b['apkText'])
   assert abs(a['apk']['w']-b['apk']['w'])<2 and abs(a['apk']['x']-b['apk']['x'])<2,(a['apk'],b['apk'])
   assert a['creditText']==b['creditText']=='Vibecoded by Angelo Caringal'
   assert a['privacyText']==b['privacyText']
   assert a['privacy']['y']<a['credit']['y']<a['mail']['y'] and abs(a['mail']['y']-a['git']['y'])<2
   assert min(a['mail']['w'],a['mail']['h'],a['git']['w'],a['git']['h'])>=44
   assert a['mailStyle']['font']==a['gitStyle']['font']=='0px' and 'none'!=a['mailStyle']['mask'] and 'none'!=a['gitStyle']['mask']
   assert abs((a['mail']['x']+a['git']['right'])/2-w/2)<4
   assert a['scrollWidth']<=w+2
   proof.append({'engine':eng,'viewport':[w,h],'before':b,'after':a})
   print('PASS compact centered icon links and unchanged APK width/link/text',eng,w,flush=True)
  browser.close()
(E/'geometry.json').write_text(json.dumps(proof,indent=2))
