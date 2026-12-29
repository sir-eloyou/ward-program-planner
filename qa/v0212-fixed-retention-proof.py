"""Exact public v0.2.12 in-app update UI -> public v0.2.13. Disposable emulator only."""
from pathlib import Path
import os,time,re,hashlib,json
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
# Real network from startup, unlike the normal offline program-browser fixtures.
src=src.replace('sh("svc","wifi","disable");sh("svc","data","disable");sh("cmd","connectivity","airplane-mode","enable")','sh("cmd","connectivity","airplane-mode","disable");sh("svc","wifi","enable");sh("svc","data","enable")')
# The online startup can show the actual released Update available modal
# before fixture seeding. Select only the observed Later button, not Close
# (the separate What's New notes). The eventual update is still via Settings.
src=src.replace('for attempt in range(5):','for attempt in range(10):',1)
src=src.replace('  close=namespace["find"](tree,"Close")\n  if close is not None and any("What\'s new"', '''  if namespace["find"](tree,"Update available") is not None:
   for j in range(6):
    t=hierarchy(capture(name+"-actual-offer-"+str(j)))
    later=next((n for n in t.iter("node") if (n.get("content-desc")=="Later" or n.get("text")=="Later") and n.get("clickable")=="true"),None)
    if later is not None:
     capture("automatic-live-v0213-update-offer-"+str(width));click_box(rect(later));time.sleep(.7);break
    sc=next((n for n in t.iter("node") if n.get("resource-id")=="ward-dialog-scroll" and n.get("scrollable")=="true"),None)
    if sc is None:break
    x,y,x2,y2=rect(sc);cx=(x+x2)//2
    sh("input","swipe",str(cx),str(y2-35),str(cx),str(y+35),"550")
   continue
  close=namespace["find"](tree,"Close")
  if close is not None and any("What's new"''',1)
assert 'automatic-live-v0213-update-offer-' in src,'Expected startup helper structure'
src=src.replace('timeout=45)','timeout=180)')
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
W,H=int(os.getenv('QA_WIDTH','390')),int(os.getenv('QA_HEIGHT','844'))
baseline='out/diagnostic-v0.2.12.apk'
ready=json.loads(Path('qa/live-v0212-update-proof-ready.json').read_text())
assert ready['versionName']=='0.2.13' and ready['versionCode']==16
assert re.fullmatch(r'[a-f0-9]{64}',ready['apkSha256'])
assert ready['canonicalUrl']=='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.13-rn-preview.1/Ward-Planner-React-Native.apk'
assert hashlib.sha256(Path(baseline).read_bytes()).hexdigest()==Path('out/diagnostic-sha256.txt').read_text().split()[0]
def visible(n):
 try:
  x,y,x2,y2=rect(n)
  return x>=0 and x2<=W*2 and x2>x+8 and y>=32 and y2>y+8 and y2<=H*2-42
 except (ValueError,TypeError):return False
def observe(tag):
 p=capture(tag);t=hierarchy(p)
 if any(n.get('text')=='Do more with the Taskbar' for n in t.iter('node')):
  done=next((n for n in t.iter('node') if n.get('resource-id')=='com.android.launcher3:id/done_button' and n.get('clickable')=='true'),None)
  if done is not None:click_box(rect(done));t=hierarchy(capture(tag+'-taskbar-dismissed'))
 return t
def find_node(t,caption,partial=False,edit=False,resource=False):
 q=caption.casefold().replace("’","'")
 hits=[]
 for n in t.iter('node'):
  if not visible(n) or (edit and n.get('class')!='android.widget.EditText'):continue
  vals=[(n.get(k) or '').casefold().replace("’","'").strip() for k in (('resource-id',) if resource else ('text','content-desc','hint'))]
  if any((q in v if partial else v==q or resource and v.endswith('/'+q)) for v in vals if v):hits.append(n)
 return next((n for n in hits if n.get('clickable')=='true'),hits[0] if hits else None)
def move(t,forward=True):
 candidates=[]
 for n in t.iter('node'):
  if n.get('scrollable')!='true' or not visible(n):continue
  x,y,x2,y2=rect(n)
  if y2-y>180 and x2-x>240:candidates.append(((y2-y)*(x2-x),(x,y,x2,y2)))
 if not candidates:return
 _,(x,y,x2,y2)=max(candidates);cx=x+min(130,(x2-x)//3);a=y2-max(50,(y2-y)//8);b=max(y+70,a-int((y2-y)*.50))
 if not forward:a,b=b,a
 sh('input','swipe',str(cx),str(a),str(cx),str(b),'500');time.sleep(.35)
def find(caption,tag,partial=False,edit=False,resource=False,forward=True,scrollable=True,retries=18):
 for i in range(retries):
  t=observe(f'{tag}-{i}');node=find_node(t,caption,partial,edit,resource)
  if node is not None:return node
  if scrollable:move(t,forward)
  else:time.sleep(.5)
 raise AssertionError('Cannot observe '+caption+' at '+tag)
def tapv(caption,tag,**kw):click_box(rect(find(caption,tag,**kw)))
def route(name):
 ids={'Dashboard':'home','Home':'home','Programs':'list','Members':'members','Settings':'settings'}
 dismissed=False
 for i in range(12):
  t=observe('route-'+name+'-'+str(i));target=find_node(t,'ward-bottom-'+ids[name],resource=True)
  if target is not None:click_box(rect(target));return
  menu=find_node(t,'Navigation menu')
  if menu is not None:click_box(rect(menu));tapv(name,'destination-'+name,scrollable=False);return
  later=find_node(t,'Later')
  if later is not None and find_node(t,'Update available',True) is not None:click_box(rect(later));continue
  if not dismissed and re.search(r'(?:mInputShown|mInputViewShown|isInputViewShown)\s*=\s*true',sh('dumpsys','input_method'),re.I):
   sh('input','keyevent','4');time.sleep(.7);dismissed=True;continue
  back=find_node(t,'Back')
  if back is not None:click_box(rect(back));continue
  if any(n.get('resource-id')=='com.android.systemui:id/quick_settings_panel' for n in t.iter('node')):sh('cmd','statusbar','collapse');continue
  move(t,False)
 raise AssertionError('Cannot route to '+name)
def close_notes():
 for i in range(5):
  t=observe('notes-'+str(i))
  if find_node(t,"What's new") is not None or find_node(t,"You're using the new version",True) is not None:
   n=find_node(t,'Close')
   if n is not None:click_box(rect(n));return
  time.sleep(.3)
def dismiss_keyboard():
 t=observe('keyboard-check')
 if any('inputmethod' in (n.get('package') or '') for n in t.iter('node')):sh('input','keyevent','4');time.sleep(.5)
start_home(baseline,W,H,1.0)
close_notes()
# Allow real startup update check/modal; dismiss only the observed optional offer.
for i in range(8):
 t=observe('startup-online-offer-'+str(i))
 later=find_node(t,'Later')
 if later is not None and find_node(t,'Update available',True) is not None:
  click_box(rect(later));break
 if find_node(t,'ward-bottom-home',resource=True) is not None and i>=3:break
 time.sleep(.6)
print('Emulator network:',sh('settings','get','global','airplane_mode_on').strip(),sh('settings','get','global','http_proxy').strip(),flush=True)
print('Active network evidence', '\n'.join(x for x in sh('dumpsys','connectivity').splitlines() if 'Active default network' in x or 'VALIDATED' in x)[:1000],flush=True)
assert 'versionName=0.2.12' in sh('dumpsys','package',pkg)
assert re.search(r'versionCode=15\b',sh('dumpsys','package',pkg))
# Create only synthetic data, inside the old public app, before real update.
route('Members');find('Member directory','baseline-members')
field=find('Search or add a name','member-input',edit=True);click_box(rect(field));sh('input','text','Synthetic%sUpdater%sName');time.sleep(.5);dismiss_keyboard();tapv('Save','member-save');find('Synthetic Updater Name','member-saved')
route('Home');tapv('Sacrament Meeting','new-program')
field=find('Not recorded','attendance-input',partial=True,edit=True);click_box(rect(field));sh('input','text','17');time.sleep(.5);dismiss_keyboard();find('17','attendance-entered',edit=True,scrollable=False)
tapv('Back','editor-back',forward=False);route('Programs');find('2 programs','baseline-two-programs');find('Attendance: 17','baseline-retained',partial=True);capture('baseline-record-retained')
route('Settings')
# Restore the actual emulator internet; no mocked transport, no sideload of candidate.
sh('cmd','connectivity','airplane-mode','disable');sh('svc','wifi','enable');sh('svc','data','enable');time.sleep(8)
for i in range(3):
 try:
  tapv('Check for updates','real-public-check-'+str(i));find('Update now','live-update-offer',retries=25);break
 except AssertionError:
  if i==2:raise
  time.sleep(5)
find('0.2.13','actual-live-update-metadata',partial=True,forward=False);capture('actual-user-update-offer');tapv('Update now','click-real-update')
# No adb sideload, cache injection, permission grant or transport substitutes.
# The only update bytes used by the installed app come from the public release.
integrity="The APK could not be verified. Do not install it."
stage="";allowed=False
for i in range(170):
 t=observe('download-state-'+str(i))
 if find_node(t,integrity,True) is not None:
  capture('actual-integrity-error')
  (root/'integrity-error-context.json').write_text(json.dumps({'baseline':'0.2.12','target':'0.2.13','priorStage':stage,'api':sh('getprop','ro.build.version.sdk').strip(),'widthDp':W,'heightDp':H,'expectedCanonicalSha256':ready['apkSha256']},indent=2))
  (root/'integrity-package-logs.txt').write_text(sh('logcat','-d','-s','PackageParser','PackageManager','PackageInstaller','ApkSignatureVerifier','ziparchive','AndroidRuntime','ReactNativeJS'))
  print('REPRODUCED native updater integrity error; previous stage:',stage,flush=True)
  print(sh('logcat','-d','-s','WardUpdateDiag'),flush=True)
  raise AssertionError('EXACT PUBLIC APK native E_INTEGRITY reproduced')
 if find_node(t,"Couldn't check",True) is not None or find_node(t,"Download failed",True) is not None:
  print('Observed network status (continuing to verify)',flush=True)
 n=find_node(t,'Allow installation')
 if n is None and not allowed and find_node(t,'Android requires permission to install updates',True) is not None:
  move(t,True);continue
 if n is not None and not allowed:
  capture('verified-download-allow-installation');print('Native verified APK reached standard install-permission flow',flush=True)
  click_box(rect(n));time.sleep(1);allowed=True
  # Test-only permission via actual Android Settings UI, no adb appops shortcut.
  for j in range(12):
   a=observe('android-install-permission-'+str(j));switch=next((x for x in a.iter('node') if visible(x) and x.get('checkable')=='true' and x.get('checked')=='false' and ('Switch' in (x.get('class') or '') or 'switch' in (x.get('resource-id') or ''))),None)
   if switch is not None:click_box(rect(switch));capture('android-install-permission-enabled');break
   toggle=find_node(a,'Allow from this source',True)
   if toggle is not None:click_box(rect(toggle));capture('android-install-permission-enabled');break
   time.sleep(.5)
  else:raise AssertionError('Could not observe actual Android installation permission toggle')
  sh('input','keyevent','4');time.sleep(2);continue
 install=find_node(t,'Update')
 if install is None:install=find_node(t,'Install')
 if install is not None and any('packageinstaller' in (n.get('package') or '') or 'permissioncontroller' in (n.get('package') or '') for n in t.iter('node')):
  capture('actual-system-package-installer-confirmation');print('PASS actual system Package Installer confirmation after native public download verification',flush=True)
  click_box(rect(install));break
 if find_node(t,'Verified update ready to install.',True) is not None:stage='verified-ready'
 elif find_node(t,'Verifying downloaded APK',True) is not None:stage='verifying'
 elif find_node(t,'Downloading update',True) is not None:stage='downloading'
 elif find_node(t,'Android installer opened',True) is not None:stage='installer-opened'
 if i%8==0:print('Observed update stage',stage,'cycle',i,flush=True)
 time.sleep(1.0)
else:raise AssertionError('Real public update did not reach actual Android installer confirmation; stage='+stage)
for i in range(30):
 time.sleep(1);pack=sh('dumpsys','package',pkg)
 if 'versionName=0.2.13' in pack and re.search(r'versionCode=16\b',pack):break
else:raise AssertionError('System confirmation did not install exact public v0.2.13')
installed=sh('pm','path',pkg).strip().splitlines()
base=next((p.removeprefix('package:') for p in installed if p.startswith('package:') and p.endswith('/base.apk')),None)
assert base,'System-installed base APK path missing'
assert sh('sha256sum',base).split()[0]==ready['apkSha256'],'System installed APK digest differs from the authorized public target'
print('PASS system-installed APK SHA-256 matches authorized canonical public v0.2.13',flush=True)
# Actual user update app opens with records retained.
# Actual installation completion is asynchronous: Open the system-installed app
# through observed Done/Open, and never Back out to launcher on stale installer.
def open_installed_app():
 for i in range(18):
  t=observe('post-install-open-'+str(i))
  if find_node(t,'ward-bottom-list',resource=True) is not None:
   return
  installed_msg=find_node(t,'App installed',partial=True)
  if installed_msg is not None:
   o=find_node(t,'Open')
   if o is not None:click_box(rect(o));time.sleep(1.2);continue
   done=find_node(t,'Done')
   if done is not None:click_box(rect(done));time.sleep(.8);continue
  if find_node(t,"What's new",partial=True) is not None or find_node(t,"You're using the new version",True) is not None:
   close=find_node(t,'Close')
   if close is not None:click_box(rect(close));time.sleep(.8);continue
   move(t,True);continue
  if any('launcher' in (n.get('package') or '') and n.get('package')!=pkg for n in t.iter('node')):
   sh('am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',pkg+'/.MainActivity');time.sleep(2);continue
  if i==7:
   sh('am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',pkg+'/.MainActivity')
  time.sleep(.8)
 raise AssertionError('System-installed application did not return to visible primary navigation')
open_installed_app()
route('Programs');find('2 programs','retained-two-programs');find('Attendance: 17','retained-attendance',partial=True);capture('actual-update-record-retained')
route('Members');find('Synthetic Updater Name','retained-member');capture('actual-update-member-retained')
route('Settings');find('App version 0.2.13','installed-version');find('Build 16','installed-build');capture('actual-update-settings-version')
(root/'actual-live-updater-proof.json').write_text(json.dumps({'api':sh('getprop','ro.build.version.sdk').strip(),'widthDp':W,'heightDp':H,'baseline':'0.2.12','installed':'0.2.13','versionCode':16,'canonicalUrl':ready['canonicalUrl'],'installedSha256':ready['apkSha256'],'retainedPrograms':2,'retainedAttendance':17,'retainedMember':'Synthetic Updater Name','nativeIntegrityVerified':True,'actualOSInstallerConfirmed':True},indent=2))
print(sh('logcat','-d','-s','WardUpdateDiag'),flush=True)
print('PASS real in-app update downloaded public v0.2.13, native integrity verified, system installer confirmed, exact installed SHA and synthetic data retained',flush=True)
