"""Exact signed review APK galleries; separate route per capture to prevent cascades."""
from pathlib import Path
import time,os
source=Path('qa/program-browser-device.py').read_text()
exec(compile(source.split("\ndismiss_notes()\n# Real Home")[0],'qa/program-browser-device.py','exec'))
def gallery(name):
 p=capture('gallery-'+name);print('GALLERY VERIFIED',name,str(p),flush=True)
def route(name,fn):
 try:fn()
 except Exception as exc:print('GALLERY BLOCKED',name,str(exc),flush=True);capture('blocked-'+name)
def reset_to_primary():
 sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes()
 for i in range(8):
  t=hierarchy(capture('gallery-reset-'+str(i)))
  if matching(t,'ward-bottom-home',resource=True) is not None:return
  btn=matching(t,'Skip for now') or matching(t,'Close') or matching(t,'Back')
  if btn is not None:click_box(rect(btn));time.sleep(.7)
  else:time.sleep(.7)
 raise AssertionError('Primary page unavailable after relaunch')
def open_editor():
 reset_to_primary();navigate('Programs');top_page()
 tapv('QA Program 01','editor-open',partial=True);check('QA Program 01','editor-title');top_page()
def selected_gallery():
 open_editor();field,toggle,role=member_anchor('gallery-field');click_box(rect(field));sh('input','text','Syn');time.sleep(.7)
 check('Synthetic Member','member-option',scrollable=False);tapv('Synthetic Member','select-member',scrollable=False)
 field,toggle,_=member_anchor('selected-member-value',role,'Synthetic Member');gallery('member-selected')
 click_box(rect(toggle));sel=check('ward-member-selected','member-selected-check',resource=True,scrollable=True)
 assert sel.get('selected')=='true' and sel.get('content-desc')=='Synthetic Member';gallery('member-checkmark')
def hymn_gallery():
 open_editor();tapv('Opening hymn','open-hymn',partial=True)
 field=find('Search hymns by number or title','hymn-search');click_box(rect(field));sh('input','text','1');time.sleep(.9)
 check('#1','hymn-result',partial=True,scrollable=False);gallery('hymn-popup')
def preview_gallery():
 open_editor();tapv('Preview','preview-open');check('Script','preview-script');gallery('preview-script')
 tapv('Agenda','preview-agenda');gallery('preview-agenda')
 tapv('Handout','preview-handout');gallery('preview-handout')
 check('Print / PDF','print-control');gallery('preview-print-controls')
def dark_gallery():
 reset_to_primary();navigate('Settings');top_page();tapv('ward-appearance-dark','choose-dark',resource=True);time.sleep(.7);gallery('dark-settings')
 navigate('Home');gallery('dark-home');navigate('Programs');check('24 programs','dark-data-count');gallery('dark-programs');navigate('Members');gallery('dark-members')
dismiss_notes()
restore=source[source.index("# Import synthetic JSON"):source.index("\nnavigate('Programs')\ncheck('24 programs'")]
exec(compile(restore,'qa/program-browser-device.py','exec'))
# Define helper from exact same-binary anchor audit.
block=source[source.index('def member_anchor('):source.index("\ntop_page();card=find(\'ward-program-open\'",source.index("def member_anchor("))]
exec(compile(block,'qa/program-browser-device.py','exec'))
route('member-selection',selected_gallery)
route('hymn',hymn_gallery)
route('preview',preview_gallery)
route('dark',dark_gallery)
print('Gallery complete (inspect GALLERY VERIFIED and GALLERY BLOCKED)',width,height,flush=True)
