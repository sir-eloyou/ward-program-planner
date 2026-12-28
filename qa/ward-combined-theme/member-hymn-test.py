"""Actual local isolated Chromium UI; synthetic records only, no production API traffic."""
import json,re,pathlib,threading,urllib.parse
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path('ward-central-bikol-review');P=R/'public';E=R/'member-hymn-evidence';E.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(P),**kw)
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path.startswith('/api/apk-download-count'):
   body=b'{"status":"ok","counts":[]}';self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body);return
  return super().do_GET()
s=ThreadingHTTPServer(('127.0.0.1',8761),H);threading.Thread(target=s.serve_forever,daemon=True).start();O='http://127.0.0.1:8761'
def btn(p,name):return p.get_by_role('button',name=name,exact=True).first
def start(p):
 p.goto(O);expect(btn(p,'Sacrament Meeting')).to_be_visible(timeout=30000)
 if p.evaluate("sessionStorage.getItem('ward-planner-advisory-v1')")!='accepted':
  expect(btn(p,'Got it')).to_be_visible(timeout=20000);btn(p,'Got it').click()
def choose_member(p,name):
 box=p.locator('.directory-search input');box.fill(name);box.press('Enter')
def snap(p,name,loc=None):
 if loc is not None:loc.scroll_into_view_if_needed()
 p.screenshot(path=str(E/(name+'.png')),full_page=False)
def overflow(p):assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
with sync_playwright() as pw:
 browser=pw.chromium.launch(args=['--no-sandbox'])
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  c=browser.new_context(viewport={'width':w,'height':h},service_workers='block')
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(O) or r.request.url.startswith(('data:','blob:')) else r.abort())
  p=c.new_page();p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)));decision={'accept':True};p.on('dialog',lambda d:d.accept() if decision['accept'] else d.dismiss())
  start(p);btn(p,'Members').click();d=p.locator('.compact-directory');expect(d).to_be_visible()
  expect(d).to_contain_text('No saved names yet');snap(p,f'{w}-empty-directory',d)
  choose_member(p,'Synthetic Ada');expect(d.locator('.directory-row')).to_have_count(1)
  row=d.locator('.directory-row').first;assert row.evaluate('(el)=>getComputedStyle(el).display')=='flex';a=row.locator('.directory-name').bounding_box();z=row.locator('.directory-name-action').bounding_box();assert abs(a['y']-z['y'])<8,'Name/remove not on same row';action=row.locator('.directory-name-action');assert action.evaluate('(el)=>parseFloat(getComputedStyle(el).borderTopWidth)')==0;assert z['width']>=44 and z['height']>=44;assert z['y']-row.bounding_box()['y']>=5
  expect(d).to_contain_text('No assignments yet');assert d.bounding_box()['height']<390,'One-member card not content-height'
  snap(p,f'{w}-one-directory',d);choose_member(p,'Synthetic Bea');choose_member(p,'Synthetic Chris')
  expect(d.locator('.directory-row')).to_have_count(3);snap(p,f'{w}-many-directory',d)
  d.locator('.directory-search input').fill('zzzz');expect(d).to_contain_text('No matching names');d.locator('.directory-search input').fill('')
  decision['accept']=False;d.get_by_role('button',name='Remove from saved names: Synthetic Chris').click();expect(d.locator('.directory-row')).to_have_count(3);decision['accept']=True
  d.get_by_role('button',name='Remove from saved names: Synthetic Chris').click();expect(d.locator('.directory-row')).to_have_count(2)
  btn(p,'Sacrament Meeting').click();p.get_by_label('Program language',exact=True).select_option('0');p.get_by_label('Title',exact=True).fill('Synthetic QA meeting');p.get_by_label('Presiding',exact=True).fill('Synthetic Ada')
  opening=p.locator('summary').filter(has_text=re.compile('Opening hymn',re.I)).first;opening.scroll_into_view_if_needed();opening.click()
  picker=p.locator('.compact-hymn-picker:visible').first;expect(picker).to_be_visible()
  sel=picker.get_by_role('combobox');expect(sel).to_have_value('match');assert sel.locator('option').count()==5
  search=picker.get_by_role('searchbox');height=picker.bounding_box()['height'];search.fill('Spirit');results=picker.locator('.hymn-floating-results');expect(results).to_be_visible()
  assert abs(picker.bounding_box()['height']-height)<3,'Search results shifted editor layout'
  assert results.evaluate('(el)=>getComputedStyle(el).position')=='absolute'
  snap(p,f'{w}-hymn-floating',search)
  search.press('Escape');expect(results).to_have_count(0)
  search.press('ArrowDown');expect(p.locator(':focus')).to_have_class('hymnResult')
  p.keyboard.press('Enter');expect(picker.locator('.hymn-selected')).not_to_contain_text('No hymn selected')
  expect(sel).to_have_value('match')
  for edition in ['0','1','2']:
   sel.select_option(edition);search.fill('#2');expect(results).to_be_visible();expect(results.locator('.hymnResult').first).to_be_visible();search.press('Escape')
   expect(sel).to_have_value(edition)
  sel.select_option('3');search.fill('#16');expect(results).to_be_visible()
  candidate=results.get_by_role('button',name=re.compile('#16 An Paratubos Nagadan')).first
  expect(candidate).to_be_visible();candidate.click()
  expect(picker.locator('.hymn-selected')).to_contain_text('An Paratubos Nagadan');expect(p.get_by_label('Program language',exact=True)).to_have_value('0')
  expect(picker.locator('.hymn-selected a')).to_have_attribute('href',re.compile('churchofjesuschrist.org'))
  picker.locator('.hymn-other summary').click();expect(picker.get_by_label('Hymn number',exact=True)).to_be_visible();snap(p,f'{w}-hymn-details',picker)
  picker.locator('.hymn-other summary').click();snap(p,f'{w}-hymn-selected',picker)
  # Program assignment survives member removal and history remains reachable.
  btn(p,'Back').click();d=p.locator('.compact-directory')
  if not d.is_visible():btn(p,'Members').click()
  d.get_by_role('button',name='Synthetic Ada',exact=True).click()
  expect(d.locator('.directory-history-list')).to_contain_text('Synthetic QA meeting')
  d.get_by_role('button',name='Remove from saved names: Synthetic Ada').click()
  expect(d.locator('.directory-history-list')).to_contain_text('Synthetic QA meeting')
  expect(d.get_by_role('button',name='Save name: Synthetic Ada')).to_be_visible()
  snap(p,f'{w}-member-history',d);overflow(p);assert not errors,errors
  for locale in ['Tagalog','Cebuano','Bikol (Bicolano)','English']:
   p.locator('.languageToggle').click();p.get_by_role('menuitemradio',name=locale,exact=True).click()
   if not d.is_visible():p.get_by_role('button',name=re.compile('Members|Mga miyembro',re.I)).first.click()
   expect(d).to_be_visible();expect(d.locator('.directory-row')).to_have_count(2);overflow(p)
   assert d.bounding_box()['height']<550
   snap(p,f'{w}-locale-'+re.sub(r'[^A-Za-z]+','-',locale),d)
  print('PASS compact directory and edition picker, four interface locales',w,flush=True)
  c.close()
 browser.close()
