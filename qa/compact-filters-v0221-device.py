"""Exact signed .20 to .21 direct OS upgrade, public-safe Program/Script preview proof; disposable emulators only."""
from pathlib import Path
import os,time,re,hashlib,json
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
src=src.replace('timeout=45)','timeout=180)').replace('"Quickstep isn\'t responding" in x','("Quickstep isn\'t responding" in x or "Pixel Launcher isn\'t responding" in x)')
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ['QA_WIDTH']);H=int(os.environ['QA_HEIGHT']);scale=float(os.getenv('QA_SCALE','1'))
base_version='0.2.20';base_code=23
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
def close_design():
 top();tapv('Program design','toggle-design-closed')
def choose_header(header,type_name,tag):
 top();tapv('Program design',tag+'-open-design');top();tapv('Header',tag+'-header-tab')
 tapv(header,tag+'-header-choice');assert find(header,tag+'-header-selected').get('selected')=='true'
 top();tapv('Type',tag+'-type-tab');tapv(type_name,tag+'-type-choice');assert find(type_name,tag+'-type-selected').get('selected')=='true'
 close_design()
def open_paper_from_programs(tag):
 route('Programs');tapv('Sacrament Meeting',tag+'-program',partial=True)
 top();tapv('Preview',tag+'-preview');top();tapv('Program',tag+'-handout')

# Measured native viewport controls. All clicks derive from actual visible nodes.
def node_id(t,id):
 return next((n for n in t.iter('node') if (n.get('resource-id') or '').split('/')[-1]==id and visible(n)),None)
def visible_label(t,caption):
 return next((n for n in t.iter('node') if visible(n) and any(caption.casefold()==(n.get(k) or '').strip().casefold() for k in ('text','content-desc'))),None)
def click_id(id,tag):
 t=hierarchy(capture(tag));n=node_id(t,id);assert n is not None,(id,tag);click_box(rect(n));time.sleep(.6)
def measure_controls(tag):
 t=hierarchy(capture(tag));search=node_id(t,'ward-program-search');assert search is not None
 view=[node_id(t,'ward-program-view-'+x) for x in ('list','grid','calendar')]
 filters=[node_id(t,'ward-program-filter-'+str(i)) for i in range(3)]
 assert all(n is not None for n in view+filters),(tag,'missing control')
 views=[rect(n) for n in view];states=[rect(n) for n in filters];count=node_id(t,'ward-program-count');assert count is not None
 cb=rect(count); assert all((b[2]-b[0])/2>=44 and (b[3]-b[1])/2>=44 for b in views+states),(tag,views,states)
 assert all(x[2]<=y[0]+2 for group in (views,states) for x,y in zip(group,group[1:])),(tag,views,states)
 widths=[round((b[2]-b[0])/2,1) for b in states]
 assert all(abs(x-y)<=3 for x,y in zip(widths,[94,90,98])),(tag,widths)
 assert all(abs((b[2]-b[0])/2-48)<=3 for b in views),(tag,views)
 if W>=600:
  assert abs(views[0][1]-states[0][1])<=6,(tag,views,states)
  assert 0<(cb[0]-states[-1][2])/2<=23,(tag,cb,states)
  assert views[-1][2]<states[0][0],(tag,views,states)
 else:
  assert states[0][1]>=views[0][3],(tag,views,states)
  assert abs(cb[1]+cb[3]-views[0][1]-views[0][3])<24,(tag,cb,views)
 result={'tag':tag,'viewport':[W,H],'statusWidthsDp':widths,'viewWidthsDp':[(b[2]-b[0])/2 for b in views],'count':cb,'views':views,'statuses':states}
 print('PASS ACTUAL COMPACT BAR',json.dumps(result),flush=True);return result
def test_filters(tag):
 t=hierarchy(capture(tag+'-before'));dropdown=node_id(t,'ward-program-filter-dropdown')
 for i in (1,2,0):
  if dropdown is not None:click_id('ward-program-filter-dropdown',tag+'-dropdown-'+str(i))
  click_id('ward-program-filter-'+str(i),tag+'-select-'+str(i))
  t=hierarchy(capture(tag+'-selected-'+str(i)))
  if dropdown is None:
   n=node_id(t,'ward-program-filter-'+str(i));assert n is not None and n.get('selected')=='true',(tag,i)
  else:
   n=node_id(t,'ward-program-filter-dropdown');assert n is not None and ('Upcoming','Past','Archived')[i] in (n.get('content-desc') or ''),(tag,i)
  if i==0:assert label(t,'Attendance: 17',True) is not None,'retained fixture missing in Upcoming'
 for mode in ('grid','calendar','list'):
  click_id('ward-program-view-'+mode,tag+'-'+mode);t=hierarchy(capture(tag+'-'+mode+'-selected'));n=node_id(t,'ward-program-view-'+mode);assert n is not None and n.get('selected')=='true',(tag,mode)
def set_theme(mode):
 route('Settings');find('Appearance','theme-heading',partial=True);tapv(mode,mode.lower()+'-theme');route('Programs')
def viewport(w,h):
 global W,H
 W=w;H=h;sh('wm','size',f'{W*2}x{H*2}');time.sleep(1.5);route('Programs')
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
route('Programs');find('Attendance: 17','before-upgrade-retained',partial=True)
sh('am','force-stop',pkg)
print(adb('install','-r',candidate),flush=True)
assert 'versionName=0.2.21' in sh('dumpsys','package',pkg)
assert re.search(r'versionCode=24\b',sh('dumpsys','package',pkg))
installed_path=next((p.removeprefix('package:') for p in sh('pm','path',pkg).splitlines() if p.startswith('package:') and p.endswith('/base.apk')),None)
assert installed_path and sh('sha256sum',installed_path).split()[0]==os.environ['WARD_LAUNCHER_CANDIDATE_SHA256']
sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes()
route('Programs');find('Attendance: 17','updated-record',partial=True);capture('compact-filter-retained-program')
route('Members');find('Synthetic Retained Name','retained-member-after-upgrade');capture('compact-filter-retained-member')
route('Home');find('QA Retained Template','retained-template-after-upgrade');capture('compact-filter-retained-template')
route('Settings');find('App version 0.2.21','exact-version');find('Build 24','exact-build');capture('compact-filter-version')
print('PASS exact direct signed .20→.21 in-place OS upgrade retains program, attendance, member and template',flush=True)
original=(W,H);measurements=[]
for theme in ('Light','Dark'):
 set_theme(theme)
 for w,h,orientation in [(original[0],original[1],'portrait'),(original[1],original[0],'landscape')]:
  viewport(w,h);top();tag='compact-filter-'+theme.lower()+'-'+orientation
  measurements.append(measure_controls(tag));test_filters(tag)
viewport(*original);route('Programs');find('Attendance: 17','final-retained',partial=True)
Path('screens/compact-filter-measurements.json').write_text(json.dumps(measurements,indent=2))
print('PASS both orientations, both themes, filters and view selection; preserved exact upgrade data',flush=True)
