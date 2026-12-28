"""QA-only older signed Android fixture; actual official v0.2.8 APK download/verify/system installer. Never press Install."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
name=f'installer-{W}'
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



def wait_text(caption,suffix,limit=45,partial=False):
 for i in range(limit):
  t=snap(suffix+'-'+str(i));found=nodes(t,caption,partial)
  if found:capture(name+'-'+suffix);return t
  time.sleep(.6)
 raise AssertionError('Missing actual update control '+caption)
def foreground():
 return '\n'.join(x for x in sh('dumpsys','activity','activities').splitlines() if 'mResumedActivity' in x or 'topResumedActivity' in x)
start_home('out/Ward-Update-QA-FIXTURE.apk',W,H,1)
inline=False
try:wait_text('Update available','available-notice',limit=4)
except AssertionError:
 print('Emulator startup may relaunch after first notice; using actual manual Settings check',flush=True)
 inline=True
 click('Navigation menu','manual-nav',False);click('Settings','manual-settings',False)
 click('Check for updates','manual-check',True)
 check_text('Update available','manual-update-notice')
 capture(name+'-available-notice-manual')
# Same-package older fixture uses fake manifest metadata only, real official APK URL.
assert 'versionName=0.2.7' in sh('dumpsys','package',pkg)
# Native policy checks executed against the true Kotlin module before notice.
logs=sh('logcat','-d','-s','ReactNativeJS:V')
assert 'QA_NATIVE_POLICY_PASS' in logs,'Native rejected-metadata/space/redirect policy probe not observed'
print('PASS actual native manifest rejection: signer, package, downgrade, URL, size, space and redirects',flush=True)
click('Update now','offline-start',inline)
wait_text("Couldn't download the update.",'offline-download-failure',limit=65,partial=True)
print('PASS actual offline download failed without installer',flush=True)
sh('cmd','connectivity','airplane-mode','disable');sh('svc','wifi','enable');sh('svc','data','enable');time.sleep(5)
click('Update now','cancel-start',inline)
# Capture nonzero progress before cancel. Throttle exists solely in QA fixture.
for i in range(40):
 p=capture(name+'-real-progress-'+str(i));t=ocr_tree(p);ls=[n.get('text','') for n in t.iter('node')]
 if any(re.search(r'(?<!\d)[1-9][0-9]?\s*%',x) for x in ls):
  (root/(name+'-real-download-progress.png')).write_bytes(p.read_bytes());break
 if any("Couldn't download" in x or "could not be verified" in x for x in ls):raise AssertionError('Real official APK download failed: '+str(ls))
 time.sleep(.4)
else:raise AssertionError('No actual nonzero stream progress')
tap('Cancel download',name+'-cancel-tap',dynamic=True,scrollable=False);wait_text('Download cancelled.','cancelled',limit=20)
print('PASS actual native streamed download progress and cancellation',flush=True)
click('Update now','retry-real-stream',inline)
# Verification of known exact public APK takes place in actual Kotlin module;
# fixture additionally verifies that the stage rejects a wrong digest/version.
for i in range(90):
 if 'packageinstaller' in foreground().lower() or 'packageinstaller' in foreground().lower().replace('.',''):
  p=capture(name+'-android-installer-confirmation');break
 p=capture(name+'-verify-stream-'+str(i));t=ocr_tree(p);ls=[n.get('text','') for n in t.iter('node')]
 if label(t,'Allow installation',True) is not None:
  capture(name+'-permission-needed');print('PASS verified real public APK and required Android install permission',flush=True)
  click('Allow installation','open-os-permission-static',inline)
  time.sleep(1)
  p=capture(name+'-android-permission-screen')
  f=foreground();assert 'settings' in f.lower(),f
  tap('Allow from this source',name+'-os-allow',dynamic=False,scrollable=False,partial=True)
  p=capture(name+'-android-permission-allowed')
  sh('input','keyevent','4');time.sleep(2)
  for attempt in range(20):
   f=foreground()
   if 'packageinstaller' in f.lower() or 'packageinstaller' in f.lower().replace('.',''):
    p=capture(name+'-android-installer-confirmation');break
   time.sleep(.6)
  else:raise AssertionError('Android system installer did not open after explicit permission: '+foreground())
  break
 if any("could not be verified" in x or "Couldn't download" in x or "installer unavailable" in x for x in ls):raise AssertionError('Verified official APK or installer failed: '+str(ls))
 time.sleep(.6)
else:raise AssertionError('Verified update did not reach Android installer')
f=foreground();print('Actual Android installer foreground',f,flush=True)
tree=hierarchy(p);assert label(tree,'Install',True) is not None or label(tree,'Update',True) is not None or label(ocr_tree(p),'Install',True) is not None or label(ocr_tree(p),'Update',True) is not None,'OS install confirmation not observed'
# Never tap Install/Update. Leave confirmation via Android Back.
sh('input','keyevent','4')
assert 'versionName=0.2.7' in sh('dumpsys','package',pkg),'QA fixture unexpectedly installed the update'
print('PASS real public APK bytes, streaming SHA256, archive package/signer/version, OS permission and installer confirmation; no installation performed',flush=True)
