from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import os
ROOT=Path('qa/ward-program-view-concept').resolve()
OUT=Path('concept-evidence');OUT.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',8787),H);Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w,h in [(390,844),(768,1024),(1366,900)]:
  c=b.new_context(viewport={'width':w,'height':h})
  q=c.new_page()
  for view in ['list','grid','calendar']:
   q.goto('http://127.0.0.1:8787/index.html?view='+view)
   q.evaluate('document.fonts.ready');expect(q.locator('.program').first).to_be_visible()
   assert q.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   q.screenshot(path=str(OUT/f'Ward-Planner-Web-{view.title()}-Concept-{w}.png'),full_page=True)
   if view!='calendar':
    expect(q.locator('.pagination')).to_contain_text('1–8 of 24')
    q.get_by_role('button',name='Next page').click();expect(q.locator('.pagination')).to_contain_text('9–16 of 24')
    q.get_by_label('Search programs').fill('Ward Council');expect(q.locator('.program').first).to_be_visible();assert q.locator('.pagination').count()==0
   else:
    expect(q.locator('.agenda')).to_contain_text('Ward Council')
    q.locator('[data-date="10"]').click();expect(q.locator('.agenda')).to_contain_text('Fast & Testimony')
  c.close()
 b.close()
server.shutdown()
print('PASS standalone interactive concept rendering and mock pagination/search/calendar')
