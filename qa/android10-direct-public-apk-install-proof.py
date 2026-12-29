"""Exact public v0.2.12 to 0.2.13 direct official download -> Android file manager/system Package Installer UI. No adb target install or uninstall."""
from pathlib import Path
import os,time,re,hashlib,json
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
# Allow slow disposable-emulator baseline installation; actual target installation
# remains the Android Package Installer UI, never adb.
src=src.replace('stderr=sp.STDOUT,timeout=45)','stderr=sp.STDOUT,timeout=180 if args and args[0]=="install" else 45)',1)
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
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
W,H=int(os.getenv('QA_WIDTH','390')),int(os.getenv('QA_HEIGHT','844'))
baseline='out/baseline-v0.2.12.apk'
ready=json.loads(Path('qa/live-v0212-update-proof-ready.json').read_text())
assert ready['versionName']=='0.2.13' and ready['versionCode']==16
assert re.fullmatch(r'[a-f0-9]{64}',ready['apkSha256'])
assert ready['canonicalUrl']=='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.13-rn-preview.1/Ward-Planner-React-Native.apk'
assert hashlib.sha256(Path(baseline).read_bytes()).hexdigest()=='86a6fbbe1f80184643acf955b83cae311b0b42b516abe87fb198d679dac306d7'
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
 for i in range(12):
  t=observe('route-'+name+'-'+str(i));target=find_node(t,'ward-bottom-'+ids[name],resource=True)
  if target is not None:click_box(rect(target));return
  menu=find_node(t,'Navigation menu')
  if menu is not None:click_box(rect(menu));tapv(name,'destination-'+name,scrollable=False);return
  later=find_node(t,'Later')
  if later is not None and find_node(t,'Update available',True) is not None:click_box(rect(later));continue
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

# Test-only browser-like app obtains fresh official bytes via Android OS
# DownloadManager with true HTTPS. This is not the Ward updater. It only
# hands a digest-verified content URI to actual Package Installer on tap.
adb('install','-r','out/direct-downloader-helper.apk')
sh('am','start','-W','-n','com.wardqa.directdownload/.DirectActivity')
for i in range(90):
 t=observe('direct-downloader-'+str(i))
 if find_node(t,'Official APK download failed') is not None:
  capture('actual-direct-download-failure')
  print(sh('logcat','-d','-s','WardDirectQA'),flush=True)
  raise AssertionError('Actual Android DownloadManager official APK failed')
 exact=find_node(t,'Verified official APK')
 button=find_node(t,'Open verified official APK')
 if exact is not None and button is not None and button.get('enabled')=='true':
  capture('actual-direct-download-file')
  print(sh('logcat','-d','-s','WardDirectQA'),flush=True)
  assert ready['apkSha256'] in sh('logcat','-d','-s','WardDirectQA')
  click_box(rect(button));break
 time.sleep(.6)
else:raise AssertionError('Actual DownloadManager did not verify official APK')
allowed=False
for i in range(40):
 t=observe('direct-installer-'+str(i));labels=[(n.get('text') or '')+' '+(n.get('content-desc') or '') for n in t.iter('node')]
 installer=any('packageinstaller' in (n.get('package') or '') or 'permissioncontroller' in (n.get('package') or '') for n in t.iter('node'))
 if installer and any('not installed' in x.casefold() or 'problem parsing' in x.casefold() for x in labels):
  capture('direct-system-installer-rejection');raise AssertionError('Android system Package Installer rejected exact public APK')
 update=find_node(t,'Update')
 if update is None:update=find_node(t,'Install')
 if installer and update is not None:
  assert any(x.strip()=='Ward Program Planner' for x in labels),'Expected actual Ward Program Planner system installer confirmation'
  capture('direct-actual-system-installer-confirmation')
  print('PASS Android10 system Package Installer actual Ward Planner confirmation',flush=True)
  click_box(rect(update));break
 settings=find_node(t,'Settings')
 if installer and settings is not None and any('unknown' in x.casefold() or 'security' in x.casefold() or 'not allowed' in x.casefold() for x in labels):
  capture('direct-install-source-permission-required');click_box(rect(settings));time.sleep(.7);continue
 if any('Allow from this source' in x for x in labels):
  switch=next((x for x in t.iter('node') if visible(x) and x.get('checkable')=='true' and x.get('checked')=='false' and ('Switch' in (x.get('class') or '') or 'switch' in (x.get('resource-id') or ''))),None)
  if switch is None:switch=find_node(t,'Allow from this source',True)
  if switch is not None and not allowed:
   click_box(rect(switch));capture('direct-install-source-permission-enabled');allowed=True;sh('input','keyevent','4');time.sleep(1);continue
 # Some Devices return to Files after permission; reselect same observed filename.
 item=find_node(t,'Open verified official APK')
 if item is not None and allowed:click_box(rect(item));continue
 time.sleep(.7)
else:raise AssertionError('No actual Android system confirmation for exact official file')
for i in range(30):
 time.sleep(1);pack=sh('dumpsys','package',pkg)
 if 'versionName=0.2.13' in pack and re.search(r'versionCode=16\b',pack):break
else:raise AssertionError('System Package Installer did not install exact public v0.2.13')
installed=sh('pm','path',pkg).strip().splitlines()
base=next((p.removeprefix('package:') for p in installed if p.startswith('package:') and p.endswith('/base.apk')),None)
assert base and sh('sha256sum',base).split()[0]==ready['apkSha256'],'Actual installed exact public APK hash mismatch'
print('PASS actual installed base APK digest equals official canonical v0.2.13',flush=True)
# Standard OS completion may remain on-screen even after the package version
# has changed. Open the installed app via the real completion button first;
# if OS returns to its launcher/test source, relaunch without clearing data.
for i in range(18):
 t=observe('direct-postinstall-'+str(i))
 labels=[(n.get('text') or '')+' '+(n.get('content-desc') or '') for n in t.iter('node')]
 installer=any('packageinstaller' in (n.get('package') or '') or 'permissioncontroller' in (n.get('package') or '') for n in t.iter('node'))
 if installer and any('App installed' in x for x in labels):
  opened=find_node(t,'Open')
  if opened is None:opened=find_node(t,'Done')
  if opened is not None:capture('direct-system-install-completed');click_box(rect(opened));time.sleep(1);continue
 if find_node(t,"What's new") is not None and find_node(t,"You're using the new version",True) is not None:
  closed=find_node(t,'Close')
  if closed is not None:click_box(rect(closed));time.sleep(.6);continue
  move(t,True);continue
 if find_node(t,'ward-bottom-home',resource=True) is not None:break
 if any('launcher' in (n.get('package') or '') or 'com.wardqa.directdownload'==(n.get('package') or '') for n in t.iter('node')):
  print(sh('am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',pkg+'/.MainActivity'),flush=True)
  time.sleep(2);continue
 time.sleep(.7)
else:raise AssertionError('New exact app not visible after bounded actual system completion/open')
route('Programs');find('2 programs','retained-two-programs');find('Attendance: 17','retained-attendance',partial=True);capture('direct-update-retained-program')
route('Members');find('Synthetic Updater Name','retained-member');capture('direct-update-retained-member')
route('Settings');find('App version 0.2.13','installed-version');find('Build 16','installed-build');capture('direct-update-installed-version')
(root/'direct-update-proof.json').write_text(json.dumps({'api':sh('getprop','ro.build.version.sdk').strip(),'route':'fresh official public HTTPS via Android DownloadManager -> verified content URI -> actual OS Package Installer Update','baseline':'0.2.12','installed':'0.2.13','versionCode':16,'installedSha256':ready['apkSha256'],'retainedPrograms':2,'retainedAttendance':17,'retainedMember':'Synthetic Updater Name','noTargetAdbInstall':True,'noUninstall':True},indent=2))
print('PASS Android10 direct public APK file installed via actual Android system Update, exact hash and old records retained',flush=True)
