"""Actual signed Android updater Settings/version and installed release notes. Disposable fake record only."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
name=f'updates-{W}'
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
  f=next((n for n in nodes(t,caption,True) if n.get('class')=='android.widget.EditText'),None)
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


def route(route_name,suffix):
 top();click('Navigation menu',suffix+'-menu',False);click(route_name,suffix+'-route',False)
def app_launch(suffix):
 sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(3)
 for i in range(6):
  t=snap(suffix+'-'+str(i));got=nodes(t,'Got it')
  if got:namespace['click'](got[0]);time.sleep(.7);continue
  return t
 raise AssertionError('New app did not launch')
def installed_dialog(suffix):
 for i in range(8):
  t=snap(suffix+'-'+str(i))
  if nodes(t,"What's new") and nodes(t,"Close") and any('0.2.9' in x for x in namespace['labels'](t)):
   capture(name+'-'+suffix);return
  time.sleep(.8)
 raise AssertionError('Installed-version What\'s New dialog missing')
def settings_view(suffix):
 route('Settings',suffix)
 for i in range(10):
  t=snap(suffix+'-version-'+str(i))
  if nodes(t,'App version 0.2.9',True) and nodes(t,'Build 12',True):
   capture(name+'-'+suffix+'-version');return
  scroll()
 raise AssertionError('Native runtime version or build missing')
def manual_check(suffix,online=False):
 click('Check for updates',suffix+'-check')
 for i in range(12):
  t=snap(suffix+'-result-'+str(i));ls=namespace['labels'](t)
  assert not any('Update available' in x for x in ls),'False newer-version notice'
  if any("You're up to date." in x or "Couldn't check." in x or "Update service is busy." in x or "Update information is unavailable" in x for x in ls):
   capture(name+'-'+suffix+'-result');print('Actual manual check result',W,'online' if online else 'offline',ls,flush=True);return
  time.sleep(.7)
 raise AssertionError('Manual check status not observed')
# Actual upgrade from public v0.2.8, retaining a synthetic program.
start_home('baseline/v028.apk',W,H,1.3 if W==320 else 1)
top();time.sleep(.5);capture(name+'-dashboard-before-church-focus')
click('Sacrament Meeting','old-create');enter_field('Title','QA Existing Program')
top();click('Back','old-save',False)
sh('am','force-stop',pkg);adb('install','-r','out/Ward-Planner-React-Native.apk')
t=app_launch('upgrade-launch');installed_dialog('after-install-whats-new');click('Close','close-installed',False)
assert 'versionName=0.2.9' in sh('dumpsys','package',pkg)
settings_view('settings');time.sleep(7);manual_check('offline')
# Explicit reopening is possible, but ordinary restart no duplicate installed notes.
click("What's new",'manual-notes');installed_dialog('settings-whats-new');click('Close','close-manual',False)
t=app_launch('repeat-launch');time.sleep(2)
t=snap('repeat-no-popup');assert not nodes(t,"What's new"),'Unexpected repeated installed notes'
route('Programs','existing-programs')
for i in range(12):
 t=snap('retained-program-'+str(i))
 if any('QA Existing Program' in x for x in namespace['labels'](t)):capture(name+'-existing-preserved');break
 scroll()
else:raise AssertionError('Original synthetic program missing after upgrade')
# Current public release is older. A real internet check must not show an update;
# explicit rate-limit/offline feedback is acceptable if runner network is restricted.
sh('cmd','connectivity','airplane-mode','disable');sh('svc','wifi','enable');sh('svc','data','enable');time.sleep(3)
settings_view('online-settings');manual_check('online',True)
# Fresh install, disposable data only: installed version notes appear once.
start_home('out/Ward-Planner-React-Native.apk',W,H,1.3 if W==320 else 1)
installed_dialog('fresh-install-whats-new');click('Close','fresh-close',False)
top();time.sleep(.5);check_text('Ward Program Planner','dashboard-after-church-focus')
t=app_launch('fresh-repeat');time.sleep(2);assert not nodes(snap('fresh-repeat-no-popup'),"What's new")
print('PASS actual Android runtime versionCode12, v0.2.8 upgrade retained program, installed and fresh release notes once, Settings reopen, offline/current-release feedback',W,flush=True)
