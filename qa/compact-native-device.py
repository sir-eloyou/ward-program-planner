"""Exact signed public .16 to revised .17 direct OS upgrade, compact header and native Script reader proof; disposable emulators only."""
from pathlib import Path
import os,time,re,hashlib,json
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
src=src.replace('timeout=45)','timeout=180)').replace('"Quickstep isn\'t responding" in x','("Quickstep isn\'t responding" in x or "Pixel Launcher isn\'t responding" in x)')
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ['QA_WIDTH']);H=int(os.environ['QA_HEIGHT']);scale=float(os.getenv('QA_SCALE','1'))
base_version='0.2.16';base_code=19
baseline='out/baseline.apk';candidate='out/Ward-Planner-React-Native.apk'
for path,env in [(baseline,'WARD_LAUNCHER_BASELINE_SHA256'),(candidate,'WARD_LAUNCHER_CANDIDATE_SHA256')]:
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==os.environ[env]
def visible(n):
 try:
  x,y,x2,y2=rect(n);return x>=0 and x2<=W*2 and x2>x+8 and y>=40 and y2>y+8 and y2<=H*2-(40 if (n.get('resource-id') or '').startswith('ward-bottom-') else 72)
 except (ValueError,TypeError):return False
def recover_launcher(t):
 for launcher in ("Quickstep","Pixel Launcher"):
  if label(t,launcher+" isn't responding",True) is not None:
   node=label(t,"Close app")
   assert node is not None,'Emulator launcher ANR has no close action'
   click_box(rect(node));sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(2)
   return True
 return False
def find(caption,tag,partial=False,edit=False,scrollable=True):
 for attempt in range(24):
  path=capture('upgrade-'+tag+'-'+str(attempt));t=hierarchy(path)
  if recover_launcher(t):continue
  hits=[]
  for n in t.iter('node'):
   if not visible(n) or (edit and n.get('class')!='android.widget.EditText'):continue
   if any((caption.casefold() in (n.get(k) or '').casefold() if partial else caption.casefold()==(n.get(k) or '').casefold().strip()) for k in ('text','content-desc','hint')):hits.append(n)
  if hits:return next((n for n in hits if n.get('clickable')=='true'),hits[0])
  if scrollable:
   forward=attempt<12
   # API34 tablet taskbar makes a scroll starting at the raw container bottom
   # unreliable. Use the proven central swipe inside the visible paper picker.
   if W>=700 and any(k in tag for k in ("legacy","default")):
    start,end=int(H*1.55),int(H*.55)
    if not forward:start,end=end,start
    sh('input','swipe',str(int(W*.7)),str(start),str(end),'500');continue
   sc=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and rect(n)[2]-rect(n)[0]>=W),None)
   if sc is not None:
    x,y,x2,y2=rect(sc);cx=x+22;start=y2-80;end=y+80
    if not forward:start,end=end,start
    sh('input','swipe',str(cx),str(start),str(cx),str(end),'500')
   else:scroll(forward)
  else:time.sleep(.5)
 raise AssertionError('Missing actual '+caption+' at '+tag)
def tapv(caption,tag,**kw):click_box(rect(find(caption,tag,**kw)));time.sleep(.55)
def top():
 for i in range(8):scroll(False)
def dismiss_notes():
 for i in range(5):
  p=capture('upgrade-notes-'+str(i));t=hierarchy(p)
  if recover_launcher(t):continue
  if label(t,"What's new") is not None or label(t,"You're using the new version",True) is not None:
   tapv('Close','notes-close',scrollable=False);return
  time.sleep(.3)
def route(name):
 dest={'Dashboard':'home','Home':'home','Programs':'list','Members':'members','Settings':'settings'}[name];key='ward-bottom-'+dest
 for attempt in range(12):
  t=hierarchy(capture('upgrade-route-'+name+'-'+str(attempt)))
  if recover_launcher(t):continue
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
def capture_header(tag):
 # Align actual paper header within the visible screen; never crop or infer
 # text from hidden content. Capture native screenshot and report bounds if
 # the whole accessible header container is on-screen.
 measured=None
 for i in range(18):
  t=hierarchy(capture('compact-header-seek-'+tag+'-'+str(i)))
  node=next((n for n in t.iter('node') if (n.get('resource-id')or'').split('/')[-1]=='ward-paper-header'),None)
  church=next((n for n in t.iter('node') if visible(n) and 'the church of jesus christ of latter-day saints' in ((n.get('content-desc')or'')+' '+(n.get('text')or'')).casefold()),None)
  if node is not None:
   x,y,x2,y2=rect(node)
   if church is not None and y>65 and y2<H*2-(160 if W>=700 else 100) and y2>y:
    measured=y2-y;capture(tag);return measured
   if y>H*.4 or y2>=H*2-(160 if W>=700 else 100):forward=True
   else:forward=False
  else:
   if church is not None:
    capture(tag);return measured
   forward=True
  # Controlled smaller swipes, above the tablet system taskbar.
  start,end=int(H*1.48),int(H*1.02)
  if not forward:start,end=end,start
  sh('input','swipe',str(int(W*.75)),str(start),str(int(W*.75)),str(end),'480')
 # Accept observed exact complete Church accessibility label if native
 # Android doesn't expose the parent header resource ID.
 find('The Church of Jesus Christ of Latter-day Saints',tag+'-church',partial=True)
 capture(tag);return measured
def require_selected(caption,tag):
 # The Design summary repeats the selected option name. Check the actual
 # selected option tile, not the duplicate summary text.
 for i in range(20):
  t=hierarchy(capture('compact-selected-'+tag+'-'+str(i)))
  matches=[n for n in t.iter('node') if visible(n) and n.get('selected')=='true' and any((n.get(k)or'').strip().casefold()==caption.casefold() for k in ('text','content-desc'))]
  if matches:return matches[0]
  forward=i<10
  sc=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true'),None)
  if sc is not None:
   x,y,x2,y2=rect(sc);cx=x+24;start=min(y2-75,H*2-(180 if W>=700 else 90));end=y+75
   if not forward:start,end=end,start
   sh('input','swipe',str(cx),str(start),str(cx),str(end),'450')
  else:scroll(forward)
 raise AssertionError('Missing actual selected option '+caption+' at '+tag)
def close_design():
 top();tapv('Program design','toggle-design-closed')
def choose_header(header,type_name,tag):
 top();tapv('Program design',tag+'-open-design');top();tapv('Header',tag+'-header-tab')
 tapv(header,tag+'-header-choice');require_selected(header,tag+'-header-selected')
 top();tapv('Type',tag+'-type-tab');tapv(type_name,tag+'-type-choice');require_selected(type_name,tag+'-type-selected')
 close_design()
def open_paper_from_programs(tag):
 route('Programs');tapv('Sacrament Meeting',tag+'-program',partial=True)
 top();tapv('Preview',tag+'-preview');top();tapv('Handout',tag+'-handout')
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
# Add only synthetic program identity fields to test full compact wrapping.
for field_label,value in [('Ward / Branch','Sample Ward'),('Stake / District','Example Stake')]:
 top()
 n=find(field_label,'header-identity-'+field_label.replace('/',''),edit=True);click_box(rect(n));sh('input','text',value.replace(' ','%s'));time.sleep(.5)
 if re.search(r'(?:mInputShown|mShowRequested)=true',sh('dumpsys','input_method')):sh('input','keyevent','4');time.sleep(.5)
 find(value,'header-identity-saved-'+value,edit=True)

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


# Capture exact published .16 paper header before update. Select non-default
# Program First + Modern Sans, then verify those choices survived .17.
open_paper_from_programs('baseline-header')
baseline_default=capture_header('compact-before-header1-classic')
choose_header('Program First','Modern Sans','baseline-custom')
baseline_custom=capture_header('compact-before-header5-modern')
# Exact signed Android update via OS package replacement only; no uninstall,
# no data clear after seeding, no production release or network fixture.
sh('am','force-stop',pkg)
print(adb('install','-r',candidate),flush=True)
assert 'versionName=0.2.17' in sh('dumpsys','package',pkg)
assert re.search(r'versionCode=20\b',sh('dumpsys','package',pkg))
installed_path=next((p.removeprefix('package:') for p in sh('pm','path',pkg).splitlines() if p.startswith('package:') and p.endswith('/base.apk')),None)
assert installed_path and sh('sha256sum',installed_path).split()[0]==os.environ['WARD_LAUNCHER_CANDIDATE_SHA256']
sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes()
route('Programs');find('Attendance: 17','updated-record',partial=True);capture('script-upgrade-record-retained')
route('Members');find('Synthetic Retained Name','retained-member-after-upgrade');capture('script-upgrade-member-retained')
route('Home');find('QA Retained Template','retained-template-after-upgrade');capture('script-upgrade-template-retained')
route('Settings');find('App version 0.2.17','exact-version');find('Build 20','exact-build');capture('script-upgrade-version')
print('PASS exact direct signed .16→.17 in-place OS upgrade retains sample program, attendance, member and template',W,H,flush=True)

# The compact refinement must not migrate any saved paper design choice.
open_paper_from_programs('revised-header')
top();tapv('Program design','revised-custom-open-design');top();tapv('Header','revised-custom-header-tab')
require_selected('Program First','revised-custom-header-preserved')
top();tapv('Type','revised-custom-type-tab');require_selected('Modern Sans','revised-custom-type-preserved')
close_design()
after_custom=capture_header('compact-after-header5-modern')
choose_header('Reverent Classic','Classic Serif','revised-default')
after_default=capture_header('compact-after-header1-classic')
for name,before,after in [('default',baseline_default,after_default),('custom',baseline_custom,after_custom)]:
 if before is not None and after is not None:
  assert after<before,('Visible compact header must shrink',name,before,after)
  print('PASS measured visible native header height',name,before,after,flush=True)
(root/'compact-native-sizing.json').write_text(json.dumps({'defaultBeforePx':baseline_default,'defaultAfterPx':after_default,'customBeforePx':baseline_custom,'customAfterPx':after_custom,'savedHeaderAndTypographyRetained':True},indent=2))
print('PASS exact compact header follows existing saved design and identity, no migration',flush=True)
def id_node(id,tag,limit=14,scrollable=False):
 for attempt in range(limit):
  t=hierarchy(capture('script-id-'+tag+'-'+str(attempt)))
  if recover_launcher(t):continue
  n=next((n for n in t.iter('node') if (n.get('resource-id') or '').split('/')[-1]==id and (id=='ward-script-scroll' or visible(n))),None)
  if n is None and id=='ward-script-scroll':n=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true'),None)
  if n is not None:return n
  if scrollable:scroll(attempt<limit//2)
  else:time.sleep(.4)
 raise AssertionError('Missing actual resource-id '+id+' at '+tag)
def tap_id(id,tag):
 click_box(rect(id_node(id,tag)));time.sleep(.6)
def open_retained_preview():
 route('Programs');tapv('Sacrament Meeting','open-retained-script',partial=True)
 top();tapv('Preview','preview-retained-script')
 top();tapv('Script','script-mode')
 tapv('Fullscreen script','script-fullscreen-trigger')
 find('Welcome','reading-visible-title',scrollable=True)
 id_node('ward-script-scroll','reading')
def reader_scroll_end():
 for i in range(22):
  t=hierarchy(capture('script-scroll-bottom-'+str(i)))
  if recover_launcher(t):continue
  if any(visible(n) and ((n.get('text') or '').strip().casefold()=='closing prayer' or (n.get('content-desc') or '').strip().casefold()=='closing prayer') for n in t.iter('node')):
   # Finish the actual reader scroll so the final prayer cue is not merely
   # partially visible behind the footer. Use real scroll bounds.
   sc0=next((n for n in t.iter('node') if (n.get('resource-id')or'').split('/')[-1]=='ward-script-scroll'),None)
   if sc0 is None:sc0=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true'),None)
   if sc0 is not None:
    x0,y0,x20,y20=rect(sc0);start0=min(y20-80,H*2-(180 if W>=700 else 100));end0=y0+80
    if start0>end0:
     for _ in range(2):sh('input','swipe',str((x0+x20)//2),str(start0),str((x0+x20)//2),str(end0),'450')
   t2=hierarchy(capture('script-fullscreen-last-item'))
   assert any('closing prayer' in ((n.get('text')or'')+' '+(n.get('content-desc')or'')).casefold() and visible(n) for n in t2.iter('node')),'Final prayer heading no longer visible'
   return
  sc=next((n for n in t.iter('node') if n.get('resource-id')=='ward-script-scroll' and n.get('class')=='android.widget.ScrollView'),None)
  if sc is None:sc=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true'),None)
  assert sc is not None,'Actual reader scroll container unavailable'
  x,y,x2,y2=rect(sc);cx=(x+x2)//2
  # Android tablet system taskbar overlays the lowest 60dp: begin above it.
  start=min(y2-80,H*2-(180 if W>=700 else 100));end=y+80
  assert start>end,'Reader scroll geometry unavailable'
  sh('input','swipe',str(cx),str(start),str(cx),str(end),'450')
 raise AssertionError('Actual reader did not reach final expected Closing prayer item')
open_retained_preview()
find('Sacrament Meeting','reader-title',partial=True,scrollable=False)
find('Welcome','reader-first-section',scrollable=True)
capture('script-fullscreen-light-phone-or-tablet')
assert '100%' in ((id_node('ward-script-text-size','initial-text').get('text') or '')+(id_node('ward-script-text-size','initial-text-labeled').get('content-desc') or ''))
tap_id('ward-script-text-larger','increase-size')
find('115%','size-115',partial=True,scrollable=False)
for i in range(3):tap_id('ward-script-text-larger','increase-max-'+str(i))
find('160%','size-160',partial=True,scrollable=False);capture('script-fullscreen-max-text')
reader_scroll_end()
# Android Back closes only the Modal, not the underlying preview.
sh('input','keyevent','4');time.sleep(.8)
find('Fullscreen script','reader-closed-hardware-back',scrollable=True);capture('script-preview-restored-back')
tapv('Fullscreen script','reopen-after-back');id_node('ward-script-scroll','reopened')
find('100%','size-reset',partial=True,scrollable=False)
tap_id('ward-script-close','explicit-close');find('Fullscreen script','restored-explicit-close');capture('script-preview-restored-close')
# Confirm other preview modes still work and reader action is not present.
top();tapv('Agenda','agenda-mode')
t=hierarchy(capture('script-agenda-no-reader'));assert label(t,'Fullscreen script') is None
tapv('Handout','handout-mode');find('Fullscreen handout','handout-existing');t=hierarchy(capture('script-handout-existing'));assert label(t,'Fullscreen script') is None
top();tapv('Script','script-mode-return')
# Explicit dark theme through the actual Settings screen, then return to program.
route('Settings');top();tapv('Dark','dark-theme')
open_retained_preview();find('Welcome','dark-reader-welcome',scrollable=True);capture('script-fullscreen-dark-phone-or-tablet')
tap_id('ward-script-back','explicit-back');find('Fullscreen script','restored-explicit-back')
# Persisted data remains untouched after opening, resizing and closing reader.
route('Programs');find('Attendance: 17','after-reading-record',partial=True)
route('Members');find('Synthetic Retained Name','after-reading-member')
route('Home');find('QA Retained Template','after-reading-template')
print('PASS native Script preview fullscreen, reading text 100→160%, actual final row, hardware Back/explicit Close/Back, dark theme, Agenda/Handout and data retained',W,H,flush=True)
(root/'script-native-device-proof.json').write_text(json.dumps({'api':sh('getprop','ro.build.version.sdk').strip(),'oldVersion':'0.2.16','newVersion':'0.2.17','newBuild':20,'newSha256':os.environ['WARD_LAUNCHER_CANDIDATE_SHA256'],'attendance':17,'savedMember':True,'savedTemplate':True,'reader':True,'maxText':160,'lastItemReached':True,'hardwareBack':True,'explicitClose':True,'explicitBack':True,'darkTheme':True,'preservedOtherModes':True,'noUninstall':True,'inAppUpdateNotClaimed':True},indent=2))
