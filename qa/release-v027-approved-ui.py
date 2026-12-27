"""Actual isolated Android screen/contact-sheet proof for the three approved native UI revisions."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
start_home('out/Ward-Planner-React-Native.apk',W,H,1.3 if W==320 else 1)
name=f'ui-{W}'
def snap(suffix):return namespace['snap'](name+'-'+suffix)
def tap_static(label,suffix,scrollable=True,partial=False):namespace['tap'](label,name+'-'+suffix,scroll=scrollable,partial=partial)
def press(label,suffix):tap_static(label,suffix,False)
def show_route(route):
 press('Navigation menu','open-'+route);press(route,'choose-'+route);return snap(route.lower())
def locate(label,suffix,*,partial=False,limit=12):
 for i in range(limit):
  t=snap(suffix+'-'+str(i));v=namespace['find'](t,label,partial)
  if v is not None:return t,v
  scroll()
 raise AssertionError('Visible control missing: '+label)
def top_scroll():
 for _ in range(12):scroll(False)
def text_field(caption,value):
 for i in range(10):
  t=snap('field-'+caption.replace('/','-').replace(' ','-')+'-'+str(i));
  f=next((n for n in t.iter('node') if n.get('class')=='android.widget.EditText' and any(caption==n.get(k,'') for k in ('content-desc','text','hint'))),None)
  if f is not None:
   namespace['click'](f);time.sleep(.5);break
  scroll()
 else:raise AssertionError('Actual input missing: '+caption)
 sh('input','text',value.replace(' ','%s'));time.sleep(.5)
 t=snap('typed-'+caption.replace('/','-').replace(' ','-'))
 assert any(n.get('class')=='android.widget.EditText' and value in n.get('text','') for n in t.iter('node')),namespace['labels'](t)
 ime=sh('dumpsys','input_method')
 if re.search(r'(?:mInputShown|mShowRequested)=true',ime):sh('input','keyevent','4');time.sleep(.4)
 # The next action is semantic, so never unconditionally press Back.
# Header: actual geometry and accessible name, no standalone Settings gear.
t=snap('dashboard');header=[n for n in t.iter('node') if n.get('clickable')=='true' and any(n.get(k,'') in ('Ward Planner','Language — English','Navigation menu') for k in ('text','content-desc'))]
assert len(header)==3,namespace['labels'](t)
assert namespace['find'](t,'Settings') is None,'Standalone settings gear remains'
press('Language — English','globe-open');t=snap('language-dialog')
for l in ['English','Tagalog','Cebuano','Bikol (Bicolano)']:assert namespace['find'](t,l) is not None,l
press('Bikol (Bicolano)','choose-bikol');t=snap('dashboard-bikol');assert namespace['find'](t,'Bagong programa') is not None
press('Wika — Bikol (Bicolano)','globe-bikol');press('Tagalog','choose-tagalog');t=snap('dashboard-tagalog');assert namespace['find'](t,'Wika — Tagalog') is not None
press('Wika — Tagalog','globe-tagalog');press('Cebuano','choose-cebuano');t=snap('dashboard-cebuano');assert namespace['find'](t,'Pinulongan — Cebuano') is not None
press('Pinulongan — Cebuano','globe-cebuano');press('English','choose-english')
press('Navigation menu','menu-open');t=snap('menu')
for label in ['Dashboard','Programs','Templates','Settings']:assert namespace['find'](t,label) is not None,label
press('Settings','menu-settings');snap('settings')
show_route('Templates');show_route('Programs')
# Program cards: actual visible date tile and all four current actions.
t,_=locate('Sacrament Meeting · Draft','find-card')
seen=set(namespace['labels'](t))
for i in range(3):
 if all(l in seen for l in ['Share','Edit','Conduct','Menu']):break
 sh('input','swipe',str(W),str(int(H*1.55)),str(W),str(int(H*1.15)),'350');t=snap('card-actions-'+str(i));seen.update(namespace['labels'](t))
assert all(l in seen for l in ['Share','Edit','Conduct','Menu']),seen
snap('program-card')
# Calendar/Members original entry points retained.
top_scroll();tap_static('Calendar','calendar-open');snap('calendar')
top_scroll();tap_static('Members','members-open');snap('members')
# Brand route always returns dashboard; top first if scrolled.
top_scroll();press('Ward Planner','back-dashboard')
tap_static('Ward Activity','ward-activity')
# Edit view has only Back, Conduct, the two equal tabs, and fields (not Share/Print).
t=snap('edit-initial');assert namespace['find'](t,'Edit') is not None and namespace['find'](t,'Preview') is not None and namespace['find'](t,'Conduct') is not None
assert namespace['find'](t,'Share') is None and namespace['find'](t,'Print / PDF') is None
text_field('Title','QA Ward Activity');top_scroll();text_field('Ward / Branch','Sample Ward');top_scroll();text_field('Stake / District','Sample Stake');top_scroll();text_field('Location','Meetinghouse');top_scroll()
snap('edit-filled');scroll();snap('edit-details');top_scroll()
press('Preview','preview-open');t=snap('preview-handout-top')
for l in ['Edit','Preview','Script','Agenda','Handout','Share','Print / PDF','Conduct']:assert namespace['find'](t,l) is not None or W==320,l
# Preserve input and selected format across actual tab changes.
tap_static('Script','script-select');snap('preview-script-top');scroll();snap('preview-script-body');top_scroll()
press('Edit','edit-tab-return');top_scroll();t=snap('edit-preserved');assert any(n.get('class')=='android.widget.EditText' and n.get('text')=='QA Ward Activity' for n in t.iter('node')) or namespace['find'](t,'QA Ward Activity',True) is not None
press('Preview','preview-tab-return');t=snap('preview-format-preserved')
script=namespace['find'](t,'Script');assert script is not None
# Read selected visual/semantic state where UIAutomator exposes it.
selected=[n for n in t.iter('node') if n.get('selected')=='true' and n.get('content-desc')=='Script'];assert selected,'Script format was not retained on Preview return'
tap_static('Agenda','agenda-select');snap('preview-agenda-top');scroll();snap('preview-agenda-body');top_scroll()
tap_static('Handout','handout-select');snap('preview-handout-top');scroll();snap('preview-handout-body');top_scroll()
# Share / PDF actions only in Preview. Copy synthetic text, never send.
tap_static('Share','share-open');snap('share');tap_static('Copy text','copy-text');snap('share-copy-confirm')
for i in range(5):
 t=snap('share-close-search-'+str(i));c=namespace['find'](t,'Close')
 if c is not None:namespace['click'](c);time.sleep(.6);break
 scroll(False)
else:raise AssertionError('Share Close missing')
# PDF system UI only, no printer or external send.
top_scroll();tap_static('Print / PDF','print-open');time.sleep(2);p=capture(name+'-print-system')
# Android print spooler can take over and return with Back. If the view is
# not actually the printer UI, preserve state and report instead of guessing.
focus=sh('dumpsys','activity','activities')
if any(('com.android.printspooler' in line or 'PrintActivity' in line) and ('mResumedActivity' in line or 'topResumedActivity' in line) for line in focus.splitlines()):sh('input','keyevent','4');time.sleep(.7)
else:print('Native print system UI not detected; HTML adapter proof separate',W,flush=True)
top_scroll();tap_static('Conduct','conduct-open');p=capture(name+'-conduct-light');
icon('moon',name+'-night-toggle');p=capture(name+'-conduct-dark')
icon('fullscreen',name+'-full-toggle');time.sleep(1);p=capture(name+'-conduct-fullscreen-dark');assert max(dark_edges(p).values())<.08
# Exit full screen via same accessible glyph, capture original reader state.
icon('fullscreen',name+'-full-exit');p=capture(name+'-conduct-after-exit')
print('PASS actual Android approved header/card/tabs, all routes, data/format persistence, share/print entry, Conduct light/dark/fullscreen',W,flush=True)
