"""Use exact combined review app + synthetic endpoint changes. Never load or download an APK."""
import json,pathlib,threading,sys
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent; ROOT=R/'picker';OUT=R/'proof';OUT.mkdir(exist_ok=True)
valid={'scope':'public-primary-apk-downloads','status':'ok','totalDownloads':166,'checkedAt':'2026-12-29T07:47:13Z','counts':[{'tag':'v0.2.11-rn-preview.1','downloads':15},{'tag':'historical','downloads':151}]}
state={'value':valid,'fail':False,'requests':0}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   state['requests']+=1
   b=json.dumps(state['value']).encode();self.send_response(503 if state['fail'] else 200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8839),H);threading.Thread(target=server.serve_forever,daemon=True).start();ORIGIN='http://127.0.0.1:8839'
def ready(p):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def footer(p):
 nav(p,'Programs')
 box=p.locator('#android-download');expect(box).to_be_visible(timeout=15000)
 box.scroll_into_view_if_needed();return box
def await_count(p,amount,stale=False):
 row=p.locator('[data-apk-download-count]')
 expect(row).to_have_count(1)
 expect(row.locator('strong')).to_have_text(f'{amount} total downloads'+(' (last known)' if stale else ''))
 expect(row).to_contain_text('All versions · Includes repeats.')
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 return row
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for width,height in [(390,844),(768,1024),(1366,900)]:
  # New visitor with no browser cache or local storage during API outage.
  state.update(value=valid,fail=True);cold=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
  cold.route('**/*',lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith(('data:','blob:')) else r.abort())
  coldpage=cold.new_page();coldpage.goto(ORIGIN);ready(coldpage)
  assert coldpage.evaluate("localStorage.getItem('ward-apk-cumulative-downloads-v1')===null")
  coldbox=footer(coldpage);await_count(coldpage,166,True)
  coldbox.screenshot(path=str(OUT/f'cumulative-{width}-fresh-browser-last-verified.png'));cold.close()
  state.update(value=valid,fail=False);ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
  ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith(('data:','blob:')) else r.abort())
  p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(ORIGIN);ready(p);expect(p.locator('#root footer')).to_have_count(0)
  box=footer(p);await_count(p,166)
  expect(box.locator('a.apk-download')).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.11-rn-preview.1/Ward-Planner-v0.2.11.apk')
  box.screenshot(path=str(OUT/f'cumulative-{width}-observed-count.png'))
  p.screenshot(path=str(OUT/f'cumulative-{width}-page.png'))
  # New publication has only seven downloads; display remains cumulative.
  state['value']={**valid,'totalDownloads':173,'counts':[*valid['counts'],{'tag':'v0.2.12-rn-preview.1','downloads':7}]}
  p.evaluate("""() => {document.querySelector('#android-download a.apk-download').href='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.12-rn-preview.1/Ward-Planner-v0.2.12.apk';window.dispatchEvent(new Event('online'));}""")
  await_count(p,173)
  state.update(fail=True);p.reload(wait_until='domcontentloaded');ready(p);box=footer(p);await_count(p,173,True)
  box.screenshot(path=str(OUT/f'cumulative-{width}-offline-fallback.png'))
  # Fresh server unexpectedly returning a lower total cannot zero/set the display to a per-version value.
  state.update(fail=False,value={**valid,'totalDownloads':7});p.evaluate("window.dispatchEvent(new Event('online'))")
  await_count(p,173,True)
  # Keep previous app's navigation and data; service worker still precaches hashed scripts.
  p.wait_for_function("navigator.serviceWorker.controller!==null",timeout=30000)
  ctx.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p);footer(p);await_count(p,173,True)
  ctx.set_offline(False);state['value']={**valid,'totalDownloads':178};p.evaluate("window.dispatchEvent(new Event('online'))");await_count(p,178)
  nav(p,'Members');expect(p.locator('.directory-search')).to_be_visible()
  assert not errors,errors;ctx.close();print('PASS',width,height,'actual app footer, future version, failure, local cache, offline reload, reconnect, home footer and Members navigation')
 browser.close()
server.shutdown()
