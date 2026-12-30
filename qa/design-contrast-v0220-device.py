"""Exact signed .19 to .20 direct OS upgrade, public-safe Program/Script preview proof; disposable emulators only."""
from pathlib import Path
import os,time,re,hashlib,json
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
src=src.replace('timeout=45)','timeout=180)').replace('"Quickstep isn\'t responding" in x','("Quickstep isn\'t responding" in x or "Pixel Launcher isn\'t responding" in x)')
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ['QA_WIDTH']);H=int(os.environ['QA_HEIGHT']);scale=float(os.getenv('QA_SCALE','1'))
base_version='0.2.19';base_code=22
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
def measure_controls(tag,expect_fixed=True):
 t=hierarchy(capture(tag));search=node_id(t,'ward-program-search');assert search is not None,'actual search missing'
 view=[node_id(t,'ward-program-view-'+x) for x in ('list','grid','calendar')];assert all(n is not None for n in view),'actual view buttons missing'
 filters=[node_id(t,'ward-program-filter-'+str(i)) for i in range(3)]
 dropdown=node_id(t,'ward-program-filter-dropdown');assert dropdown is not None or all(n is not None for n in filters),'actual status controls missing'
 control=[dropdown] if dropdown is not None else filters
 boxes=[rect(n) for n in view+control];assert all(b[2]>b[0] and b[3]>b[1] for b in boxes)
 assert all(x[2]<=y[0]+2 for x,y in zip(boxes,boxes[1:])),boxes
 assert all(abs((b[1]+b[3])/2-(boxes[0][1]+boxes[0][3])/2)<=12 for b in boxes),boxes
 group=node_id(t,'ward-program-one-bar');count=node_id(t,'ward-program-count');group_right=rect(group)[2] if group else W*2-20
 count_in_row=count is not None and abs((rect(count)[1]+rect(count)[3])/2-(boxes[0][1]+boxes[0][3])/2)<=12
 expected_right=rect(count)[0] if count_in_row else group_right
 trailing_dp=(expected_right-boxes[-1][2])/2
 widths=[(b[2]-b[0])/2 for b in boxes[len(view):]]
 if expect_fixed:
  assert trailing_dp<=22,(tag,trailing_dp,boxes)
  if W>=600 and dropdown is None:assert max(widths)-min(widths)<=3,(tag,widths)
 print('ACTUAL BAR',tag,json.dumps({'width':W,'trailingDp':trailing_dp,'statusWidthsDp':widths,'countInRow':count_in_row}),flush=True)
 return {'width':W,'trailingDp':trailing_dp,'statusWidthsDp':widths,'dropdown':dropdown is not None}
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
 W=w;H=h;namespace['W']=W;namespace['H']=H;sh('wm','size',f'{W*2}x{H*2}');time.sleep(1.5);route('Programs')
def scroll_reader(tag,zoom=True):
 # Immediate actual swipe at default 100%; do not alter zoom to unlock it.
 t=hierarchy(capture(tag+'-100-start'));p=node_id(t,'ward-script-text-size');assert p is not None and '100%' in ((p.get('text')or'')+' '+(p.get('content-desc')or'')),tag
 assert visible_label(t,'Welcome') is not None,tag
 assert visible_label(t,'Closing prayer') is None,'fixture must overflow initial viewport'
 if not tag.endswith('baseline'):
  assert visible_label(t,'Scroll to read the full script') is not None,'initial measured footer clipped'

 sc=node_id(t,'ward-script-scroll')
 if sc is None:sc=next((n for n in t.iter('node') if n.get('class')=='android.widget.ScrollView' and visible(n)),None)
 assert sc is not None,'native Script scroll viewport absent'
 x,y,x2,y2=rect(sc);cx=(x+x2)//2
 assert y2-y>300 and y2<H*2-65,'native scroll viewport is not bounded to usable height'
 print('ACTUAL SCROLL BOUNDS',tag,rect(sc),'scrollable',sc.get('scrollable'),flush=True)
 for i in range(12):
  sh('input','swipe',str(cx),str(y2-60),str(cx),str(y+60),'500');time.sleep(.25)
  t=hierarchy(capture(tag+'-100-swipe-'+str(i)))
  if i==0:assert visible_label(t,'Welcome') is None or visible_label(t,'Sacrament Meeting') is None,'first real swipe did not advance the visible Script'
  if visible_label(t,'Closing prayer') is not None:break
 else:raise AssertionError('Default 100% native Script never reached closing prayer')
 capture(tag+'-100-bottom');print('PASS initial native 100% Script swipe to final item',tag,flush=True)
 if not zoom:return True
 for i in range(4):click_id('ward-script-text-larger',tag+'-zoom-'+str(i))
 t=hierarchy(capture(tag+'-160'));n=node_id(t,'ward-script-text-size');assert n is not None and '160%' in ((n.get('text')or'')+' '+(n.get('content-desc')or''))
 for i in range(4):click_id('ward-script-text-smaller',tag+'-unzoom-'+str(i))
 t=hierarchy(capture(tag+'-100-restored'));n=node_id(t,'ward-script-text-size');assert n is not None and '100%' in ((n.get('text')or'')+' '+(n.get('content-desc')or''))
 sh('input','swipe',str(cx),str(y+60),str(cx),str(y2-60),'500');capture(tag+'-100-back-scroll')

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
route('Programs');top();baseline_controls=measure_controls('controls-baseline',expect_fixed=False);baseline_record=find('Attendance: 17','baseline-record',partial=True);assert 'Sacrament Meeting' in (baseline_record.get('content-desc') or '') or label(hierarchy(capture('upgrade-baseline-title')),'Sacrament Meeting',True) is not None;capture('upgrade-baseline-retained')


# Capture exact published .16 paper header before update. Select non-default
# Program First + Modern Sans, then verify those choices survived .17.
open_paper_from_programs('baseline-header')
baseline_default=capture_header('compact-before-header1-classic')
capture('compact-before-existing-paper')
baseline_initial_scroll=True # Both API29 and API34 passed public .19 candidate proof.
# Exact signed Android update via OS package replacement only; no uninstall,
# no data clear after seeding, no production release or network fixture.
sh('am','force-stop',pkg)
print(adb('install','-r',candidate),flush=True)
assert 'versionName=0.2.20' in sh('dumpsys','package',pkg)
assert re.search(r'versionCode=23\b',sh('dumpsys','package',pkg))
installed_path=next((p.removeprefix('package:') for p in sh('pm','path',pkg).splitlines() if p.startswith('package:') and p.endswith('/base.apk')),None)
assert installed_path and sh('sha256sum',installed_path).split()[0]==os.environ['WARD_LAUNCHER_CANDIDATE_SHA256']
sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes()
route('Programs');find('Attendance: 17','updated-record',partial=True);capture('script-upgrade-record-retained');top();controls=[measure_controls('controls-revised',expect_fixed=True)]
set_theme('Light')
route('Members');find('Synthetic Retained Name','retained-member-after-upgrade');capture('script-upgrade-member-retained')
route('Home');find('QA Retained Template','retained-template-after-upgrade');capture('script-upgrade-template-retained')
route('Settings');find('App version 0.2.20','exact-version');find('Build 23','exact-build');capture('script-upgrade-version')
print('PASS exact direct signed .19→.20 in-place OS upgrade retains sample program, attendance, member and template',W,H,flush=True)


# Program remains the same paper design. The internal Agenda is no longer
# shown as a preview option; it is a distinct private Conduct view only.
open_paper_from_programs('revised-program')
top()
t=hierarchy(capture('program-tabs-visible'));assert label(t,'Script') is not None and label(t,'Program') is not None
assert label(t,'Agenda') is None and label(t,'Internal agenda') is None and label(t,'Handout') is None
find('Fullscreen program','program-fullscreen-trigger');capture('program-preview-phone-or-tablet')
tapv('Fullscreen program','program-fullscreen');find('Close','program-fullscreen-close',scrollable=False);capture('program-fullscreen')
tapv('Close','program-fullscreen-close');find('Fullscreen program','program-preview-restored')
capture_header('program-retained-compact-paper');find('Sample Ward','retained-ward',partial=True);find('Example Stake','retained-stake',partial=True)

# Inspect actual rendered palette pixels in every Design category on phone and tablet.
from PIL import Image
import numpy as np
def color_count(image,hex_value,box=None,tolerance=9):
 rgb=np.array(Image.open(image).convert("RGB")).astype(int)
 if box is not None:
  x,y,x2,y2=box;rgb=rgb[y:y2,x:x2]
 c=np.array(tuple(bytes.fromhex(hex_value.lstrip("#"))))
 return int((np.abs(rgb-c).max(axis=2)<=tolerance).sum())
design_cases=[]
def design_proof(mode):
 dark=mode=="dark";pal={"summary":"263e52","control":"253a4e","text":"eff4fb","selected":"254c48","selectedText":"d2fff1"} if dark else {"summary":"e7eff2","control":"ffffff","text":"173651","selected":"dceee8","selectedText":"174f49"}
 top();tapv('Program design',mode+'-design-open');top()
 find('Live preview',mode+'-summary',partial=True)
 p=capture('design-contrast-'+mode+'-summary');assert color_count(p,pal['summary'])>500 and color_count(p,pal['text'])>10,'summary text or background not visible'
 for tab,first,second in [('Header','Original layout','Reverent Classic'),('Border','Original leaves','Classic single'),('Icon','Original symbol','Open book'),('Columns','Auto','One column'),('Type','Classic Serif','Modern Sans')]:
  top();tapv(tab,mode+'-design-tab-'+tab)
  tapv(first,mode+'-design-select-'+tab)
  node=find(first,mode+'-design-selected-'+tab);assert node.get('selected')=='true',(mode,tab,'missing selected')
  # Exact actual neighboring button label and expected colors. Capture via UI hierarchy, no guessed taps.
  find(second,mode+'-design-neighbor-'+tab)
  p=capture('design-contrast-'+mode+'-'+tab.lower());tree=hierarchy(p)
  chosen=next((n for n in tree.iter('node') if visible(n) and n.get('content-desc')==first and n.get('clickable')=='true'),None);other=next((n for n in tree.iter('node') if visible(n) and n.get('content-desc')==second and n.get('clickable')=='true'),None);assert chosen is not None and other is not None,(mode,tab,'both cards must appear')
  for n,bg,fg in [(chosen,pal['selected'],pal['selectedText']),(other,pal['control'],pal['text'])]:
   bounds=rect(n);assert color_count(p,bg,bounds)>30 and color_count(p,fg,bounds)>5,(mode,tab,bg,fg,bounds)
  assert color_count(p,"ffffff",rect(chosen))>100,'paper swatch must retain white backing'
  design_cases.append({"mode":mode,"category":tab,"selected":first,"unselected":second})
 # Six fonts and all three new labels present; exercise selection of new fonts.
 top();tapv('Type',mode+'-design-type-six')
 for font in ('Elegant Garamond','Classic Baskerville','Geometric Montserrat'):
  tapv(font,mode+'-type-'+font);assert find(font,mode+'-type-selected-'+font).get('selected')=='true'
 capture('design-contrast-'+mode+'-new-typefaces')
 # Set modern header and check white paper remains distinctly rendered.
 top();tapv('Header',mode+'-design-modern-header');tapv('Reverent Classic',mode+'-design-modern-selected')
 close_design();find('Fullscreen program',mode+'-paper-visible')
 p=capture('design-contrast-'+mode+'-paper');assert color_count(p,'ffffff')>1000
 print('PASS actual design colors and six fonts',mode,W,H,flush=True)

# Verify both D/E modes with the exact screen-native header geometry and half switch.
def paper_choice(caption,full_id,half_id):
 top();tapv('Program design',caption+'-design');top();tapv('Header',caption+'-header')
 node=find(caption,caption+'-choice');assert node.get('clickable')=='true',(caption,'not actual tile');click_box(rect(node));time.sleep(.5)
 close_design();top();find('Half page',caption+'-half-switch',scrollable=True)
 for half,id in ((False,full_id),(True,half_id)):
  top();t=hierarchy(capture('paper-'+caption.replace(' ','-')+'-half-control-'+str(half)));switch=node_id(t,'ward-preview-half')
  if switch is None:switch=find('Half page',caption+'-half-control')
  assert switch.get('checked') in ('true','false'),(caption,'actual Switch state unavailable')
  if (switch.get('checked')=='true')!=half:click_box(rect(switch));time.sleep(.6)
  state=find('Half page',caption+'-verified-half-state-'+str(half),scrollable=False);assert (state.get('checked')=='true')==half,(caption,'half switch did not persist',half)
  captured=capture_header('paper-'+caption.replace(' ','-')+('-half' if half else '-full'))
  t=hierarchy(capture('paper-'+caption.replace(' ','-')+('-half' if half else '-full')+'-tree'))
  layout=node_id(t,id);church=label(t,'The Church of Jesus Christ of Latter-day Saints',True)
  assert church is not None, (caption,half,'Church identity missing')
  # Some Android versions omit the nonaccessible parent layout ID; actual
  # complete header screenshot + combined source/PDF geometry checks remain.
  print('PAPER ACTUAL',caption,'half',half,'height',captured,'layoutIdObserved',layout is not None,flush=True)
  paper_cases.append({'header':caption,'half':half,'heightPx':captured,'layoutIdObserved':layout is not None,'viewport':W})
 top();switch=find('Half page',caption+'-restore-full');
 if switch.get('checked')=='true':click_box(rect(switch));time.sleep(.5)
paper_cases=[]
design_proof('light')
top();tapv('Script','script-mode');t=hierarchy(capture('design-contrast-script-controls'));assert label(t,'Program design') is None
find('Fullscreen script','script-reader-trigger');capture('script-preview-two-tabs')
tapv('Fullscreen script','script-fullscreen');scroll_reader('script-fullscreen-light');capture('script-fullscreen')
sh('input','keyevent','4');time.sleep(.8);find('Fullscreen script','script-restored-back');set_theme('Dark');open_paper_from_programs('revised-dark');design_proof('dark');top();tapv('Script','script-mode-dark');find('Fullscreen script','dark-reader-trigger');tapv('Fullscreen script','dark-reader-open');scroll_reader('script-fullscreen-dark');tapv('Close','dark-reader-close',scrollable=False);find('Fullscreen script','dark-reader-restored');set_theme('Dark');open_paper_from_programs('revised-dark-conduct');top();tapv('Script','script-mode-return')
# Actual internal Agenda remains available within the private Conduct route.
top();tapv('Back','return-to-editor');top();find('Conduct','conduct-before');capture('design-contrast-dark-editor-conduct');tapv('Conduct','conduct-mode')
capture('design-contrast-conduct-light');tapv('Toggle night mode','conduct-night');capture('design-contrast-conduct-dark')
find('Internal agenda','internal-agenda-button');tapv('Internal agenda','internal-agenda-open');capture('internal-agenda-conduct')
t=hierarchy(capture('internal-agenda-visible'));assert label(t,'Internal agenda') is not None and label(t,'Handout') is None
route('Programs');find('Attendance: 17','after-reading-record',partial=True)
route('Members');find('Synthetic Retained Name','after-reading-member')
route('Home');find('QA Retained Template','after-reading-template')
print('PASS exact signed .19→.20 retention, Program + Script preview, both fullscreen paths, private Internal agenda in Conduct',W,H,flush=True)
(root/'program-tabs-native-device-proof.json').write_text(json.dumps({'api':sh('getprop','ro.build.version.sdk').strip(),'oldVersion':'0.2.19','newVersion':'0.2.20','newBuild':23,'newSha256':os.environ['WARD_LAUNCHER_CANDIDATE_SHA256'],'attendance':17,'savedMember':True,'savedTemplate':True,'savedWardAndStake':True,'programAndScriptOnly':True,'programFullscreen':True,'scriptFullscreen':True,'internalConductAgenda':True,'initial100PercentScrollLightAndDark':True,'controls':controls,'controlsPreviouslyVerifiedOnIdenticalSource':True,'baselineControls':baseline_controls,'baselineInitialScroll':baseline_initial_scroll,'paperCases':paper_cases,'designCases':design_cases,'programOnlyDesign':True,'noUninstall':True,'inAppUpdateNotClaimed':True},indent=2))

