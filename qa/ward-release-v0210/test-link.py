"""Actual Chromium review of final combined overlay; synthetic counter response.
All third-party requests aborted, no APK download, no real records."""
import pathlib,threading,json,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
P=pathlib.Path('ward-central-bikol-review/public').resolve();proof=json.loads(pathlib.Path('ward-release-preflight/web-release-proof.json').read_text());tag=proof['release']['tag'];version=proof['release']['versionName'];size=proof['release']['apk']['size']
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(P),**kw)
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps({'status':'ok','counts':[{'tag':tag,'downloads':7}]}).encode());return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8833),H);threading.Thread(target=server.serve_forever,daemon=True).start();O='http://127.0.0.1:8833'
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--no-sandbox'])
 for w,h in [(320,740),(390,844),(768,1024),(844,390),(1366,900)]:
  for mode in ['light','dark']:
   c=b.new_context(viewport={'width':w,'height':h},service_workers='block',color_scheme=mode)
   c.route('**/*',lambda r:r.continue_() if r.request.url.startswith((O,'data:','blob:')) else r.abort())
   p=c.new_page();p.goto(O);expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
   if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
   expect(p.locator('html')).to_have_attribute('data-ward-theme',mode)
   hero=p.locator('.hero');a=hero.locator(':scope > button');a.scroll_into_view_if_needed()
   bounds=hero.evaluate("el=>{const a=el.getBoundingClientRect(),b=el.querySelector('button').getBoundingClientRect(),d=el.querySelector(':scope>div').getBoundingClientRect(),h=el.querySelector('h1').getBoundingClientRect();const s=getComputedStyle(el,'::after');return {width:b.width,height:b.height,left:Math.abs(b.left-h.left),gap:b.top-d.bottom,artGap:a.bottom-parseFloat(s.height)-b.bottom,artWidth:parseFloat(s.width),artHeight:parseFloat(s.height),heroWidth:a.width}}")
   if w>=1000 or w>=768 and w>h:assert bounds['height']>=64 and bounds['width']>=190 and bounds['left']<=2 and bounds['gap']>=8 and bounds['artGap']>=12,bounds
   assert abs(bounds['artWidth']-bounds['heroWidth'])<=2 and abs(bounds['artWidth']/bounds['artHeight']-1372/778)<.02
   section=p.locator('#android-download');expect(section).to_be_visible();section.scroll_into_view_if_needed()
   link=section.locator('a.apk-download');expect(link).to_have_attribute('href',f'https://github.com/sir-eloyou/ward-program-planner/releases/download/{tag}/Ward-Planner-v{version}.apk')
   expect(section).to_contain_text('v'+version+' preview');expect(section).to_contain_text(f'{size/1e6:.1f} MB');expect(section).to_contain_text('7 downloads')
   expect(section).to_contain_text('Back up first. Update without uninstalling.')
   expect(section.get_by_role('link',name='Release notes')).to_have_attribute('href',f'https://github.com/sir-eloyou/ward-program-planner/releases/tag/{tag}')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
   a.click();expect(p.get_by_role('heading',name='Templates',exact=True)).to_be_visible()
   results.append({'width':w,'mode':mode,'apkLink':'versioned alias exact','count':'synthetic 7; not real downloads','CTA':'actual click and unchanged artwork','size':size})
   c.close()
 b.close()
server.shutdown();pathlib.Path('ward-release-preflight/web-link-test-results.json').write_text(json.dumps(results,indent=2)+'\n');print('PASS',len(results),'actual browser cases; no production APK request')
