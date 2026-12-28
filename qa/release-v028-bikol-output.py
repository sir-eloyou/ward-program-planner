"""Synthetic cold upgrade from published v0.2.6 to released v0.2.7 then exact draft. No real records or external share."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
name=f'locale-{W}'
def snap(suffix):return namespace['snap'](name+'-'+suffix)
def visible(n):
 try:
  x,y,x2,y2=tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
  return n.get('package')==pkg and x2>x+8 and y2>y+8 and x>=0 and x2<=W*2 and y>=0 and y2<=H*2-10
 except ValueError:return False
def nodes(tree,caption,partial=False):
 q=caption.casefold()
 return [n for n in tree.iter('node') if visible(n) and any((q in (n.get(k) or '').casefold() if partial else q==(n.get(k) or '').casefold().strip()) for k in ('content-desc','text','hint'))]
def click(caption,suffix,scrollable=True,partial=False):
 for i in range(14):
  t=snap(suffix+'-'+str(i));found=nodes(t,caption,partial)
  if found:
   node=next((n for n in found if n.get('clickable')=='true'),found[0]);namespace['click'](node);time.sleep(.6);return
  if scrollable:scroll()
  else:time.sleep(.5)
 raise AssertionError('Visible actual control not found: '+caption)
def top():
 for _ in range(10):scroll(False)
def enter_field(caption,value):
 for i in range(14):
  t=snap('find-field-'+str(i))
  f=next((n for n in nodes(t,caption) if n.get('class')=='android.widget.EditText'),None)
  if f is not None:namespace['click'](f);time.sleep(.5);break
  scroll()
 else:raise AssertionError('Missing visible field: '+caption)
 sh('input','text',value.replace(' ','%s'));time.sleep(.6)
 t=snap('typed-field');assert any(n.get('class')=='android.widget.EditText' and value in n.get('text','') for n in t.iter('node')),namespace['labels'](t)
 ime=sh('dumpsys','input_method')
 if re.search(r'(?:mInputShown|mShowRequested)=true',ime):sh('input','keyevent','4');time.sleep(.5)
def upgrade(path):
 sh('am','force-stop',pkg);adb('install','-r',path)
 sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4)
 for i in range(5):
  t=snap('restarted-'+str(i));found=nodes(t,'Got it')
  if found:namespace['click'](found[0]);time.sleep(.8);continue
  if any('Ward Planner' in x for x in namespace['labels'](t)):return
  time.sleep(.7)
 raise AssertionError('Updated application not visible')
def check_text(caption,suffix,expected=True):
 for i in range(8):
  t=snap(suffix+'-'+str(i))
  if any(caption.casefold() in x.casefold() for x in namespace['labels'](t)):
   capture(name+'-'+suffix);return
  scroll()
 raise AssertionError('Actual expected output absent: '+caption)
def open_legacy():
 top();click('Menu sa paglibot','open-menu',False);click('Mga programa','route-programs',False)
 for i in range(12):
  t=snap('legacy-card-'+str(i))
  if any('QA Legacy Meeting' in x for x in namespace['labels'](t)) and nodes(t,'Baguhon'):
   click('Baguhon','edit-legacy',False);return
  scroll()
 raise AssertionError('Legacy fake program missing after update')
def script_preview(suffix,word):
 top();click('Hilingon',suffix+'-preview',False);click('Iskrip',suffix+'-script',False);check_text(word,suffix+'-script-output')
def back_home():
 top();click('Baguhon','back-edit',False);click('Bumalik','back-home',False)
start_home('baseline/v026.apk',W,H,1.3 if W==320 else 1)
click('Sacrament Meeting','old-new')
enter_field('Title','QA Legacy Meeting')
top();click('Back','old-back',False)
capture(name+'-v026-legacy')
upgrade('baseline/v027.apk')
click('Language — English','published-globe',False);click('Bikol (Bicolano)','published-bikol',False)
capture(name+'-published-dashboard')
open_legacy();check_text('QA Legacy Meeting','published-existing-title')
script_preview('published-legacy','Good morning')
print('REPRODUCED exact released v0.2.7 legacy implicit English output despite Bikol globe',W,flush=True)
if os.environ.get('QA_BASELINE_ONLY')=='1':raise SystemExit(0)
back_home()
# Do not change selections or stored data before the next upgrade.
upgrade('out/Ward-Planner-React-Native.apk')
assert any('Wika — Bikol (Bicolano)' in x for x in namespace['labels'](snap('draft-dashboard'))),'Bikol globe choice not retained'
open_legacy();check_text('QA Legacy Meeting','draft-existing-title')
script_preview('draft-legacy','Inaabiabi')
print('PASS cold upgrade existing title retained and generated Bikol script',W,flush=True)
top();click('Agenda','draft-agenda-tab',False);check_text('Pag-abiabi','draft-agenda')
top();click('Handout','draft-handout-tab',False);check_text('Himno para sa Sakramento','draft-handout')
top();click('Ibahagi','draft-share-open',False);check_text('Bikol (Bicolano)','draft-share-default')
top();click('Isara','draft-share-close',False)
top();click('Panginotan','draft-conduct-open',False);p=capture(name+'-draft-conduct');tree=hierarchy(p)
assert label(tree,'Inaabiabi',True) is not None or label(ocr_tree(p),'Inaabiabi',True) is not None,'Live Bikol script absent'
print('PASS actual Bikol agenda, handout, share default, Conduct',W,flush=True)
# Fresh program is created after upgrade; old record remains.
# Conduct Edit control is local-language; dynamic timer uses observed text.
tap('Baguhon',name+'-conduct-exit',dynamic=True,scrollable=False)
top();click('Bumalik','draft-home-new',False);click('Pagtipon para sa Sakramento','draft-new')
script_preview('draft-new','Inaabiabi')
print('PASS actual new program uses Bikol from globe without selecting output twice',W,flush=True)
