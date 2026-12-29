"""Capture remaining actual Android screens independently on fresh synthetic app."""
from pathlib import Path
import time,os
source=Path('qa/program-browser-device.py').read_text()
exec(compile(source.split("\ndismiss_notes()\n# Real Home")[0],'qa/program-browser-device.py','exec'))
def gallery(name):
 p=capture('gallery-'+name);print('GALLERY VERIFIED',name,str(p),flush=True)
def setup_primary():
 for i in range(10):
  tree=hierarchy(capture('fresh-primary-'+str(i)))
  if matching(tree,'ward-bottom-home',resource=True) is not None:return
  button=matching(tree,'Skip for now') or matching(tree,'Got it') or matching(tree,'Close')
  if button is not None:click_box(rect(button));time.sleep(.7);continue
  sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(2)
 raise AssertionError('Actual Ward Planner primary destination not visible')
setup_primary();dismiss_notes()
route=os.environ['QA_GALLERY_ROUTE']
if route=='hymn':
 navigate('Home');tapv('Sacrament Meeting','new-synthetic-template');check('Program details','editor');top_page()
 tapv('Opening hymn','open-hymn',partial=True)
 field=find('Search hymns by number or title','hymn-search');click_box(rect(field));sh('input','text','1');time.sleep(.8)
 check('#1','hymn-result',partial=True,scrollable=False);gallery('hymn-popup')
elif route=='preview':
 navigate('Home');tapv('Sacrament Meeting','new-synthetic-template');check('Program details','editor');top_page()
 tapv('Preview','preview-open');tapv('Script','select-script');time.sleep(.5);check('Script','preview-script');gallery('preview-script')
 tapv('Agenda','preview-agenda');gallery('preview-agenda')
 tapv('Handout','preview-handout');gallery('preview-handout')
 check('Print / PDF','print-control');gallery('preview-print-controls')
elif route=='dark':
 navigate('Settings');top_page();tapv('ward-appearance-dark','choose-dark',resource=True);time.sleep(.7);gallery('dark-settings')
 navigate('Home');gallery('dark-home')
 navigate('Programs');check('My programs','dark-programs-heading');gallery('dark-programs')
 navigate('Members');check('Member directory','dark-members-heading');gallery('dark-members')
else:raise AssertionError('unknown route '+route)
print('PASS independent gallery route',route,width,height,flush=True)
