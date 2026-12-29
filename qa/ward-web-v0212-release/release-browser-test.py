"""Verify the exact combined review after applying official Android release metadata."""
import json,pathlib,threading,sys,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent; deploy=R/'release';root=deploy/'public';out=R/'proof';out.mkdir(exist_ok=True)
meta=json.loads((R/'release-info.json').read_text());floor=sum(a['downloads'] for a in meta['snapshot']['assets']);tag=meta['tag'];version=meta['versionName'];alias='https://github.com/sir-eloyou/ward-program-planner/releases/download/'+tag+'/'+meta['aliasName']
valid={'scope':'public-primary-apk-downloads','status':'ok','totalDownloads':floor,'checkedAt':meta['snapshot']['checkedAt'],'counts':[]}
state={'value':valid,'fail':False}
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps(state['value']).encode();self.send_response(503 if state['fail'] else 200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8841),H);threading.Thread(target=server.serve_forever,daemon=True).start();ORIGIN='http://127.0.0.1:8841'
def ready(p):
 expect(p.locator('#root .hero')).to_be_visible(timeout=30000)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def footer(p):
 nav(p,'Programs');box=p.locator('#android-download');expect(box).to_be_visible();box.scroll_into_view_if_needed();return box
def assert_count(p,n,stale=False):
 expect(p.locator('[data-apk-download-count] strong')).to_have_text(f'{n} total downloads'+(' (last known)' if stale else ''))
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for width,height in [(390,844),(768,1024),(1366,900)]:
  state.update(value=valid,fail=True);ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
  ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith(('data:','blob:')) else r.abort())
  p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(ORIGIN);ready(p);expect(p.locator('#root footer')).to_have_count(0)
  with p.expect_response(lambda r: r.url==ORIGIN+'/api/apk-download-count' and r.status==503) as failed:
   box=footer(p)
  failed.value.finished();p.wait_for_timeout(100);assert_count(p,floor,True)
  expect(box.locator('a.apk-download')).to_have_attribute('href',alias)
  expect(box.get_by_role('link',name='Release notes',exact=True)).to_have_attribute('href','https://github.com/sir-eloyou/ward-program-planner/releases/tag/'+tag)
  expect(box).to_contain_text(f'v{version} preview')
  expect(box).to_contain_text(f'{meta["size"]/1e6:.1f} MB')
  state.update(fail=False);p.evaluate("window.dispatchEvent(new Event('online'))");assert_count(p,floor)
  box.screenshot(path=str(out/f'official-{width}-link-total.png'))
  state.update(value={**valid,'totalDownloads':floor+7});p.evaluate("window.dispatchEvent(new Event('online'))");assert_count(p,floor+7)
  state.update(fail=True);p.reload(wait_until='domcontentloaded');ready(p);footer(p);assert_count(p,floor+7,True)
  p.wait_for_function("navigator.serviceWorker.controller!==null",timeout=30000);ctx.set_offline(True);p.reload(wait_until='domcontentloaded');ready(p);footer(p);assert_count(p,floor+7,True);ctx.set_offline(False)
  nav(p,'Members');expect(p.locator('.directory-search')).to_be_visible()
  assert not errors,errors;ctx.close();print('PASS',width,height,'official v'+version+' alias, release notes, APK size, cumulative floor, new downloads, offline, home footer and Members')
 browser.close()
server.shutdown()
