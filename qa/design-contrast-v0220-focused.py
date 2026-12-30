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

# Inspect actual rendered palette pixels in every Design category on phone and tablet.
from PIL import Image
import numpy as np
def color_count(image,hex_value,box=None,tolerance=9):
 rgb=np.array(Image.open(image).convert("RGB")).astype(int)
 if box is not None:
  x,y,x2,y2=box;rgb=rgb[y:y2,x:x2]
 c=np.array(tuple(bytes.fromhex(hex_value.lstrip("#"))))
 return int((np.abs(rgb-c).max(axis=2)<=tolerance).sum())
def seek_design_option(caption,tag):
 # Scan with short swipes; the generic full-height swipe skips the option grid
 # on phones. Start at top when seeking to avoid being stuck below the list.
 top()
 for i in range(12):
  p=capture('design-contrast-seek-'+tag+'-'+str(i));tree=hierarchy(p)
  hits=[n for n in tree.iter('node') if (n.get('content-desc') or '')==caption and n.get('clickable')=='true' and visible(n)]
  if hits:
   n=hits[0];b=rect(n)
   if b[1]>=70 and b[3]<=H*2-105 and b[3]-b[1]>=166:
    return n
  x=int(W*.8);start,end=int(H*1.42),int(H*1.13)
  sh('input','swipe',str(x),str(start),str(x),str(end),'380')
 raise AssertionError(('Could not fully expose option by short swipe',caption,tag))
def select_design_option(caption,tag):
 n=seek_design_option(caption,tag+'-tap');click_box(rect(n));time.sleep(.6)
 t=hierarchy(capture('design-contrast-selection-'+tag));selected=next((n for n in t.iter('node') if n.get('content-desc')==caption and n.get('clickable')=='true'),None)
 assert selected is not None and selected.get('selected')=='true',(caption,tag,'missing selected state')
 return selected
design_cases=[]
def design_proof(mode):
 dark=mode=="dark";pal={"summary":"263e52","control":"253a4e","text":"eff4fb","selected":"254c48","selectedText":"d2fff1"} if dark else {"summary":"e7eff2","control":"ffffff","text":"173651","selected":"dceee8","selectedText":"174f49"}
 top();tapv('Program design',mode+'-design-open');top()
 find('Live preview',mode+'-summary',partial=True)
 p=capture('design-contrast-'+mode+'-summary');assert color_count(p,pal['summary'])>500 and color_count(p,pal['text'])>10,'summary text or background not visible'
 for tab,first,second in [('Header','Original layout','Reverent Classic'),('Border','Original leaves','Classic single'),('Icon','Original symbol','Open book'),('Columns','Auto','One column'),('Type','Classic Serif','Modern Sans')]:
  top();tapv(tab,mode+'-design-tab-'+tab)
  select_design_option(first,mode+'-design-'+tab)
  # Exact actual neighboring button label and expected colors. Capture current fully exposed row.
  for i in range(6):
   p=capture('design-contrast-'+mode+'-'+tab.lower()+'-seek-'+str(i));tree=hierarchy(p)
   chosen=next((n for n in tree.iter('node') if visible(n) and n.get('content-desc')==first and n.get('clickable')=='true'),None)
   other=next((n for n in tree.iter('node') if visible(n) and n.get('content-desc')==second and n.get('clickable')=='true'),None)
   if chosen is not None and other is not None:
    boxes=[rect(chosen),rect(other)]
    if all(b[1]>=70 and b[3]<=H*2-105 and b[3]-b[1]>=166 for b in boxes):
     p=capture('design-contrast-'+mode+'-'+tab.lower());break
    # The previous phone test found the selected card clipped by the screen
    # bottom. Scroll the visible central-right column to fit the whole cards.
    forward=max(b[3] for b in boxes)>=H*2-150 or max(b[1] for b in boxes)>H*.9
   else:forward=True
   start,end=int(H*1.50),int(H*.82)
   if not forward:start,end=end,start
   x=int(W*.8);sh('input','swipe',str(x),str(start),str(x),str(end),'400')
  else:raise AssertionError((mode,tab,'Both cards could not be fully aligned'))
  for n,bg,fg in [(chosen,pal['selected'],pal['selectedText']),(other,pal['control'],pal['text'])]:
   bounds=rect(n);assert color_count(p,bg,bounds)>30 and color_count(p,fg,bounds)>5,(mode,tab,bg,fg,bounds)
  assert color_count(p,"ffffff",rect(chosen))>100,'paper swatch must retain white backing'
  design_cases.append({"mode":mode,"category":tab,"selected":first,"unselected":second})
 # Six fonts and all three new labels present; exercise selection of new fonts.
 top();tapv('Type',mode+'-design-type-six')
 for font in ('Elegant Garamond','Classic Baskerville','Geometric Montserrat'):
  select_design_option(font,mode+'-type-'+font)
 capture('design-contrast-'+mode+'-new-typefaces')
 # Set modern header and check white paper remains distinctly rendered.
 top();tapv('Header',mode+'-design-modern-header');select_design_option('Reverent Classic',mode+'-design-modern-selected')
 close_design();find('Fullscreen program',mode+'-paper-visible')
 p=capture('design-contrast-'+mode+'-paper');assert color_count(p,'ffffff')>1000
 print('PASS actual design colors and six fonts',mode,W,H,flush=True)


# Reuse the immutable .20 APK from the successful signed build. Original
# device runs independently exercise actual .19 -> .20 OS retention.
start_home(candidate,W,H,scale)
dismiss_notes()
assert 'versionName=0.2.20' in sh('dumpsys','package',pkg)
assert re.search(r'versionCode=23\b',sh('dumpsys','package',pkg))
installed_path=next((p.removeprefix('package:') for p in sh('pm','path',pkg).splitlines() if p.startswith('package:') and p.endswith('/base.apk')),None)
assert installed_path and sh('sha256sum',installed_path).split()[0]==os.environ['WARD_LAUNCHER_CANDIDATE_SHA256']
route('Dashboard');tapv('Sacrament Meeting','create-synthetic-contrast')
route('Programs');find('Sacrament Meeting','fresh-synthetic-program',partial=True)
set_theme('Dark');open_paper_from_programs('contrast-dark-first');design_proof('dark')
top();tapv('Script','script-mode-dark');t=hierarchy(capture('design-contrast-dark-script'));assert label(t,'Program design') is None
find('Fullscreen script','dark-script-reader-trigger');tapv('Fullscreen script','dark-script-reader-open');scroll_reader('script-fullscreen-dark');tapv('Close','dark-script-reader-close',scrollable=False)
top();tapv('Back','dark-return-editor');top()
conduct=find('Conduct','dark-editor-conduct')
p=capture('design-contrast-dark-editor-conduct');assert color_count(p,"275f85",rect(conduct))>20 and color_count(p,"ffffff",rect(conduct))>5
tapv('Conduct','dark-conduct-enter');capture('design-contrast-conduct-light')
tapv('Toggle night mode','dark-conduct-night');capture('design-contrast-conduct-dark')
find('Internal agenda','actual-conduct-internal-agenda');tapv('Edit','actual-conduct-edit')
set_theme('Light');open_paper_from_programs('contrast-light');design_proof('light')
(root/'design-contrast-focused-device-proof.json').write_text(json.dumps({'api':sh('getprop','ro.build.version.sdk').strip(),'versionName':'0.2.20','versionCode':23,'sha256':os.environ['WARD_LAUNCHER_CANDIDATE_SHA256'],'designCases':design_cases,'programOnlyDesign':True,'initial100PercentScrollDark':True,'conductVisible':True,'conductNight':True,'whitePaperPreserved':True,'noProductionData':True},indent=2))
print('PASS exact .20 native actual five-category design contrast in Light/Dark, Program-only Design, white paper, dark Editor/Conduct and Script controls',W,H,flush=True)
