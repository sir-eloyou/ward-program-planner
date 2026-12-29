"""Verify actual public v0.2.12/v0.2.13 → signed v0.2.14 review candidate; no uninstall or clearing between builds."""
from pathlib import Path
import os,time,re,hashlib
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
src=src.replace('timeout=45)','timeout=180)')
src=src.replace('if any("Quickstep isn\'t responding" in x for x in ls):','if any("Quickstep isn\'t responding" in x or "Pixel Launcher isn\'t responding" in x for x in ls):')
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ['QA_WIDTH']);H=int(os.environ['QA_HEIGHT']);scale=float(os.getenv('QA_SCALE','1'))
base_version=os.environ['WARD_BASELINE_VERSION'];base_code={'0.2.12':15,'0.2.13':16}[base_version]
baseline='out/baseline.apk';candidate='out/Ward-Planner-React-Native.apk'
for path,env in [(baseline,'WARD_LAUNCHER_BASELINE_SHA256'),(candidate,'WARD_LAUNCHER_CANDIDATE_SHA256')]:
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==os.environ[env]
def visible(n):
 try:
  x,y,x2,y2=rect(n);return x>=0 and x2<=W*2 and x2>x+8 and y>=40 and y2>y+8 and y2<=H*2-(40 if (n.get('resource-id') or '').startswith('ward-bottom-') else 72)
 except (ValueError,TypeError):return False
def find(caption,tag,partial=False,edit=False,scrollable=True):
 for attempt in range(16):
  path=capture('upgrade-'+tag+'-'+str(attempt));t=hierarchy(path)
  hits=[]
  for n in t.iter('node'):
   if not visible(n) or (edit and n.get('class')!='android.widget.EditText'):continue
   if any((caption.casefold() in (n.get(k) or '').casefold() if partial else caption.casefold()==(n.get(k) or '').casefold().strip()) for k in ('text','content-desc','hint')):hits.append(n)
  if hits:return next((n for n in hits if n.get('clickable')=='true'),hits[0])
  if scrollable:scroll()
  else:time.sleep(.5)
 raise AssertionError('Missing actual '+caption+' at '+tag)
def tapv(caption,tag,**kw):click_box(rect(find(caption,tag,**kw)));time.sleep(.55)
def top():
 for i in range(8):scroll(False)
def dismiss_notes():
 for i in range(5):
  p=capture('upgrade-notes-'+str(i));t=hierarchy(p)
  if label(t,"What's new") is not None or label(t,"You're using the new version",True) is not None:
   tapv('Close','notes-close',scrollable=False);return
  time.sleep(.3)
def route(name):
 dest={'Dashboard':'home','Home':'home','Programs':'list','Members':'members','Settings':'settings'}[name];key='ward-bottom-'+dest
 for attempt in range(12):
  t=hierarchy(capture('upgrade-route-'+name+'-'+str(attempt)))
  target=next((n for n in t.iter('node') if n.get('resource-id')==key and visible(n)),None)
  if target is not None:
   click_box(rect(target));time.sleep(.5)
   confirmed=hierarchy(capture('upgrade-route-'+name+'-selected-'+str(attempt)))
   tab=next((n for n in confirmed.iter('node') if n.get('resource-id')==key and visible(n)),None)
   if tab is not None and tab.get('selected')=='true':return
   continue
  ime=sh('dumpsys','input_method')
  if re.search(r'(?:mInputShown|mShowRequested|isInputViewShown)\s*=\s*true',ime,re.I):
   sh('input','keyevent','4');time.sleep(.7);continue
  back=next((n for n in t.iter('node') if visible(n) and n.get('content-desc')=='Back' and n.get('clickable')=='true'),None)
  if back is not None:click_box(rect(back));time.sleep(.6);continue
  close=next((n for n in t.iter('node') if visible(n) and n.get('content-desc')=='Close' and n.get('clickable')=='true'),None)
  if close is not None and (label(t,"What's new") is not None or label(t,"You're using the new version",True) is not None):click_box(rect(close));continue
  time.sleep(.5)
 raise AssertionError('Missing observed fixed bottom destination '+name)
start_home(baseline,W,H,scale)
dismiss_notes()
assert 'versionName='+base_version in sh('dumpsys','package',pkg)
assert re.search(r'versionCode='+str(base_code)+r'\b',sh('dumpsys','package',pkg))
route('Members')
member=find('Search or add a name','baseline-directory-input',edit=True);click_box(rect(member));sh('input','text','Synthetic%sRetained%sName');time.sleep(.6);sh('input','keyevent','4');time.sleep(.5);tapv('Save','baseline-member-save')
find('Synthetic Retained Name','baseline-member-persisted')
# Verify the baseline data persisted across a normal process restart before
# creating the attendance fixture; this also removes stale baseline IME focus.
sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes()
route('Members');find('Synthetic Retained Name','baseline-member-retained-before-upgrade')
route('Dashboard');tapv('Sacrament Meeting','create-baseline')
# Only a synthetic attendance record is created inside the disposable app.
field=find('Not recorded','attendance-field',partial=True,edit=True)
click_box(rect(field));sh('input','text','17');time.sleep(.6)
ime=sh('dumpsys','input_method')
if re.search(r'(?:mInputShown|mShowRequested)=true',ime):sh('input','keyevent','4');time.sleep(.6)
find('17','entered-attendance',edit=True)
# Create a genuine existing template using the currently released baseline UI.
# Scroll the actual editor gutter instead of swiping in interactive fields.
for attempt in range(45):
 t=hierarchy(capture('upgrade-baseline-template-action-'+str(attempt)))
 action=next((n for n in t.iter('node') if visible(n) and n.get('content-desc')=='Save as template' and n.get('clickable')=='true'),None)
 if action is not None:click_box(rect(action));break
 sc=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and rect(n)[2]-rect(n)[0]>=W),None)
 assert sc is not None,'Baseline editor scroll container missing'
 x,y,x2,y2=rect(sc);cx=x+22;sh('input','swipe',str(cx),str(y2-75),str(cx),str(y+75),'550')
else:raise AssertionError('Baseline actual Save as template unavailable')
find('Template name','baseline-template-heading',scrollable=False)
t=hierarchy(capture('upgrade-baseline-template-name-field'));field=next((n for n in t.iter('node') if visible(n) and n.get('class')=='android.widget.EditText'),None)
assert field is not None,'Baseline actual template name input missing'
click_box(rect(field));sh('input','text','QA%sRetained%sTemplate');time.sleep(.6)
ime=sh('dumpsys','input_method')
if re.search(r'(?:mInputShown|mShowRequested|isInputViewShown)\s*=\s*true',ime,re.I):sh('input','keyevent','4');time.sleep(.6)
find('QA Retained Template','baseline-template-typed',edit=True);tapv('Save','baseline-template-save',scrollable=True);time.sleep(.8)
find('QA Retained Template','baseline-template-retained');capture('upgrade-baseline-template-retained')
route('Programs');baseline_record=find('Attendance: 17','baseline-record',partial=True);assert 'Sacrament Meeting' in (baseline_record.get('content-desc') or '') or label(hierarchy(capture('upgrade-baseline-title')),'Sacrament Meeting',True) is not None;capture('upgrade-baseline-retained')
# Real Android install -r, explicitly preserves installed app data. No clear.
sh('am','force-stop',pkg);adb('install','-r',candidate)
assert 'versionName=0.2.14' in sh('dumpsys','package',pkg)
assert re.search(r'versionCode=17\b',sh('dumpsys','package',pkg))
sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4)
# Existing app may appropriately offer the new guided tour, then What's New.
# Skip only the tour in this synthetic migration test.
for i in range(8):
 p=capture('upgrade-launch-'+str(i));t=hierarchy(p)
 skip=label(t,'Skip for now')
 if skip is None:skip=label(t,'Got it')
 if skip is not None:click_box(rect(skip));time.sleep(.7);continue
 if label(t,"What's new") is not None or label(t,"You're using the new version",True) is not None:
  dismiss_notes();continue
 if label(t,'Navigation menu') is not None or label(t,'Home') is not None:break
 time.sleep(.6)
else:raise AssertionError('Updated application did not launch to dashboard')
route('Programs');updated_record=find('Attendance: 17','updated-record',partial=True);assert 'Sacrament Meeting' in (updated_record.get('content-desc') or '') or label(hierarchy(capture('upgrade-updated-title')),'Sacrament Meeting',True) is not None;capture('upgrade-record-retained')
route('Members');find('Synthetic Retained Name','retained-member-after-upgrade');capture('upgrade-member-retained')
route('Home');find('QA Retained Template','retained-template-after-upgrade');capture('upgrade-template-retained')
route('Settings');find('App version 0.2.14','exact-version');find('Build 17','exact-build')
capture('upgrade-version-settings')
# New categories default off after upgrading. Restart the Settings route so
# notification preferences above App updates are actually visible.
route('Home');route('Settings')
observed=set();last=None;stalled=0;forward=True
for i in range(70):
 t=hierarchy(capture('upgrade-notification-preferences-'+str(i)))
 for kind in ['upcoming','ongoing','suggestion','updates']:
  n=next((n for n in t.iter('node') if n.get('resource-id')=='ward-notification-'+kind and visible(n)),None)
  if n is not None:
   assert n.get('checked')=='false','New notifications must never opt-in existing users'
   observed.add(kind)
 if len(observed)==4: capture('upgrade-notifications-off');break
 sc=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and rect(n)[2]-rect(n)[0]>=W),None)
 assert sc is not None,'Actual Settings scroll container unavailable'
 x,y,x2,y2=rect(sc);cx=x+22;bottom=y2-65;step=max(100,int((y2-y)*.26));target=max(y+45,bottom-step)
 labels=tuple((n.get('text') or n.get('content-desc'),n.get('bounds')) for n in t.iter('node') if n.get('text') or n.get('content-desc'))
 stalled=stalled+1 if labels==last else 0;last=labels
 if stalled>=2:forward=not forward;stalled=0
 if forward:sh('input','swipe',str(cx),str(bottom),str(cx),str(target),'550')
 else:sh('input','swipe',str(cx),str(target),str(cx),str(bottom),'550')
else:raise AssertionError('Actual combined notification preferences missing: '+str(observed))
installed_path=next((p.removeprefix('package:') for p in sh('pm','path',pkg).splitlines() if p.startswith('package:') and p.endswith('/base.apk')),None)
assert installed_path and sh('sha256sum',installed_path).split()[0]==os.environ['WARD_LAUNCHER_CANDIDATE_SHA256'],'Installed APK SHA mismatch'
print('PASS real Android signed install -r '+base_version+'→0.2.14 preserved synthetic member, program, attendance, saved template and default-off notifications; exact installed SHA/package version/build and app entry verified',W,H,flush=True)
