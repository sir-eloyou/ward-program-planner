"""Review-only Android program browser audit, exact release-mode candidate, disposable local app and synthetic backup."""
from pathlib import Path
import os,time,re,json,datetime
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
width=int(os.environ['QA_WIDTH']);height=int(os.environ['QA_HEIGHT']);scale=float(os.getenv('QA_SCALE','1'))
meta=json.loads(Path('out/ward-program-fixture-meta.json').read_text())
start_home('out/Ward-Planner-React-Native.apk',width,height,scale)

# Use actual accessibility bounds of the main scrollable content; a fixed tab
# bar may occupy much more of a short landscape display than a phone.
raw_hierarchy=hierarchy
content_bounds=None
def hierarchy(p):
 global content_bounds
 content_bounds=None
 t=raw_hierarchy(p)
 # A previous blind top swipe can open Android Quick Settings on launch. Only
 # dismiss this observed system overlay; never issue Back into the actual app.
 if any(n.get('resource-id')=='com.android.systemui:id/quick_settings_panel' for n in t.iter('node')):
  sh('cmd','statusbar','collapse');time.sleep(.6);t=raw_hierarchy(capture('system-shade-dismissed'))
 # If a QA gesture accidentally reaches Android Recents, select the actual
 # observed Ward Program Planner snapshot and then inspect the app again.
 if any(n.get('resource-id')=='com.android.launcher3:id/overview_panel' for n in t.iter('node')):
  app=next((n for n in t.iter('node') if n.get('content-desc')=='Ward Program Planner'),None)
  assert app is not None,'Android Recents does not show Ward Program Planner'
  click_box(rect(app));time.sleep(.8);t=raw_hierarchy(capture('recents-app-restored'))
 # Android tablet emulator may show a one-time launcher tutorial covering tabs.
 # Dismiss only the observed educational overlay on the disposable emulator.
 tutorial=any(n.get('text')=='Do more with the Taskbar' for n in t.iter('node'))
 if tutorial:
  done=next((n for n in t.iter('node') if n.get('resource-id')=='com.android.launcher3:id/done_button' and n.get('clickable')=='true'),None)
  assert done is not None,'Tablet taskbar tutorial has no visible Done action'
  click_box(rect(done));time.sleep(.6);t=raw_hierarchy(capture('taskbar-tutorial-dismissed'))
 views=[]
 for n in t.iter('node'):
  if n.get('scrollable')!='true':continue
  try:
   x,y,x2,y2=rect(n)
   if x2-x>=W and y2-y>=100:views.append(((x2-x)*(y2-y),(x,y,x2,y2)))
  except (ValueError,TypeError):pass
 if views:content_bounds=max(views)[1]
 return t
def visible(n):
 try:
  x,y,x2,y2=rect(n)
  return x>=0 and x2<=W*2 and x2>x+8 and y>=40 and y2>y+8 and y2<=H*2-(40 if (n.get('resource-id') or '').startswith('ward-bottom-') else 72)
 except (ValueError,TypeError):return False

def matching(tree,value,partial=False,resource=False):
 q=value.casefold().replace("’","'")
 hits=[]
 for node in tree.iter('node'):
  if not visible(node):continue
  fields=('resource-id',) if resource else ('text','content-desc','hint')
  vals=[(node.get(k) or '').casefold().replace("’","'").strip() for k in fields]
  if any(q in v if partial else (v==q or resource and v.endswith('/'+q)) for v in vals if v):hits.append(node)
 return next((x for x in hits if x.get('clickable')=='true'),hits[0] if hits else None)

def find(value,tag,*,partial=False,resource=False,scrollable=True,forward=True,retries=15):
 for i in range(retries):
  tree=hierarchy(capture(f'{tag}-{width}-{i}'));node=matching(tree,value,partial,resource)
  if node is not None:return node
  if scrollable:
   # Scroll inside the actual visible modal ScrollView, not the underlying page
   # or fixed Close/footer. Landscape captured bounds were [454,126][1234,466].
   sheet=matching(tree,'ward-program-sheet-scroll',resource=True)
   member_popup=matching(tree,'ward-member-suggestions',resource=True)
   if member_popup is not None:
    popup_scroll=next((n for n in member_popup.iter('node') if n.get('scrollable')=='true' and visible(n)),None)
    if popup_scroll is not None:sheet=popup_scroll
   if sheet is not None:
    x,y,x2,y2=rect(sheet);cx=(x+x2)//2
    a,b=y2-18,y+18
    if not forward:a,b=b,a
    sh('input','swipe',str(cx),str(a),str(cx),str(b),'350')
   else:
    # If the desired node is in the XML with reversed/clipped bounds, use
    # its observed location instead of jumping a whole content viewport.
    clipped=None
    if content_bounds:
     fields=('resource-id',) if resource else ('text','content-desc','hint');q=value.casefold().replace("’","'")
     for candidate in tree.iter('node'):
      vals=[(candidate.get(k) or '').casefold().replace("’","'").strip() for k in fields]
      if any(q in v if partial else v==q or resource and v.endswith('/'+q) for v in vals if v):
       try:
        x,y,x2,y2=rect(candidate);_,top,_,bottom=content_bounds
        if y>=bottom-15:clipped=(True,max(160,y-bottom+180));break
        if y2<=top+15:clipped=(False,max(160,top-y2+180));break
       except (ValueError,TypeError):pass
    scroll(*(clipped or (forward,None)))
  else:time.sleep(.4)
 raise AssertionError('Cannot observe visible '+value+' for '+tag)

def tapv(value,tag,**kw):click_box(rect(find(value,tag,**kw)))
def scroll(forward=True,distance=None):
 if content_bounds:
  x,y,x2,y2=content_bounds;cx=x+max(72,min((x2-x)//5,180));inset=max(25,min(55,(y2-y)//6));a=y2-inset
  # Tall tablets used to overshoot a just-clipped field by a full screen.
  step=max(120,min(int((y2-y)*.44),distance or int((y2-y)*.44)))
  b=max(y+inset,a-step)
 else:
  cx=W;a,b=min(int(H*1.42),H*2-270),int(H*.52)
  if distance is not None:b=max(b,a-distance)
 if not forward:a,b=b,a
 sh('input','swipe',str(cx),str(a),str(cx),str(b),'650')
def top_page():
 for _ in range(8):scroll(False)

def navigate(name):
 ids={'Home':'home','Programs':'list','Members':'members','Settings':'settings'}
 key='ward-bottom-'+ids[name]
 for i in range(10):
  # Primary destinations are fixed; do not scroll at all before observing one.
  tree=hierarchy(capture('navigation-'+name+'-'+str(i)));target=matching(tree,key,resource=True)
  if target is not None:
   click_box(rect(target));time.sleep(.7)
   observed=hierarchy(capture('navigation-destination-'+name+'-'+str(i)));selected=matching(observed,key,resource=True)
   if selected is not None and selected.get('selected')=='true':top_page();return
   continue
  back=matching(tree,'Back')
  if back is not None:click_box(rect(back));time.sleep(.7);continue
  note=matching(tree,'Close')
  if note is not None and (label(tree,"What's new") is not None or label(tree,"You're using the new version",True) is not None):click_box(rect(note));time.sleep(.5);continue
  ime=sh('dumpsys','input_method')
  if any((n.get('package') or '').startswith('com.google.android.inputmethod') for n in tree.iter('node')) and re.search(r'(?:mInputShown|isInputViewShown)\s*=\s*true',ime,re.I):
   sh('input','keyevent','4');time.sleep(.6);continue
  time.sleep(.7)
 raise AssertionError('Cannot find bottom destination '+name)

def check(value,tag,**kw):return find(value,tag,**kw)

def dismiss_notes():
 for i in range(4):
  t=hierarchy(capture('notes-'+str(i)))
  n=matching(t,'Close')
  if n is not None and (label(t,"What's new") is not None or label(t,"You're using the new version",True) is not None):click_box(rect(n));return
  time.sleep(.3)
dismiss_notes()
# Real Home has all eleven templates and no program browser or utility footer.
top_page();tree=hierarchy(capture('home-primary-nav-'+str(width)))
for dest in ['home','list','members','settings']:
 tab=matching(tree,'ward-bottom-'+dest,resource=True);assert tab is not None,'Missing fixed bottom tab '+dest
 x,y,x2,y2=rect(tab);assert x2-x>=96 and y2-y>=(132 if width>=700 and height>=560 else 120),('Bottom tab size',dest,rect(tab),width,height,scale)
assert matching(tree,'Navigation menu') is None,'No hamburger on primary Home'
assert matching(tree,'My programs') is None,'No program list on Home'
cta=check('New program','home-create-cta');capture('home-create-cta-'+str(width));click_box(rect(cta));check('Quick start','home-cta-template-jump',forward=False)
for name in ['Sacrament Meeting','Fast & Testimony','Ward Activity','Devotional','Custom Program','Baptismal Service','Youth Activity','Relief Society','Elders Quorum','Primary','Fireside']:
 check(name,'home-template-'+name)
capture('home-all-templates-'+str(width))
# Import synthetic JSON through the real Settings restore action. This never
# touches user data: start_home clears a disposable emulator first.
adb('push','out/ward-program-fixture.json','/sdcard/Download/ward-program-fixture.json')
navigate('Settings')
# A text label may be visible while the actual restore button is below viewport.
for attempt in range(20):
 tree=hierarchy(capture('restore-actual-button-'+str(attempt)))
 restore=next((n for n in tree.iter('node') if visible(n) and n.get('content-desc')=='Restore backup' and n.get('clickable')=='true'),None)
 if restore is not None:click_box(rect(restore));break
 scroll()
else:raise AssertionError('Actual clickable Restore backup button unavailable')
time.sleep(1.5)
for attempt in range(8):
 tree=hierarchy(capture('file-picker-'+str(attempt)));item=next((n for n in tree.iter('node') if visible(n) and n.get('text')=='ward-program-fixture.json' and n.get('resource-id','').endswith('/title')),None)
 if item is not None:click_box(rect(item));break
 # Landscape document picker grid may clip filename under system navigation.
 # Switch to the observed List view, then select the exact visible filename.
 if any(n.get('content-desc')=='Preview the file ward-program-fixture.json' for n in tree.iter('node')):
  list_view=matching(tree,'List view')
  if list_view is not None:click_box(rect(list_view));continue
 downloads=next((n for n in tree.iter('node') if visible(n) and n.get('text')=='Downloads' and n.get('resource-id','').endswith('/title')),None)
 if downloads is not None:click_box(rect(downloads));continue
 roots=next((node for value in ['Show roots','Open from','Navigate up'] if (node:=matching(tree,value,True)) is not None),None)
 if roots is not None:click_box(rect(roots));continue
 time.sleep(.6)
else:raise AssertionError('Synthetic file not visible in Android document picker')
check('Replace all programs?','replacement-dialog',partial=True,scrollable=False);tapv('OK','replace-confirm',scrollable=False)
time.sleep(2);dismiss_notes()
navigate('Programs')
check('24 programs','fixture-count');capture('program-list-'+str(width))
check('My programs','programs-heading');tapv('New program','jump-to-home-templates');check('Quick start','new-program-home-templates',forward=False);capture('new-program-home-'+str(width));navigate('Programs')
def choose_filter(i):
 top_page()
 tree=hierarchy(capture('filter-controls-'+str(i)))
 dropdown=matching(tree,'ward-program-filter-dropdown',resource=True)
 if dropdown is not None:click_box(rect(dropdown))
 tapv('ward-program-filter-'+str(i),'filter-select-'+str(i),resource=True)
def verify_one_bar():
 top_page();find('ward-program-one-bar','one-bar',resource=True)
 tree=hierarchy(capture('one-bar-geometry-'+str(width)))
 views=matching(tree,'ward-program-view-segment',resource=True)
 filters=matching(tree,'ward-program-filter-segment',resource=True)
 assert views is not None and filters is not None,('one bar controls not visible',width)
 a,b=rect(views),rect(filters)
 assert abs((a[1]+a[3])-(b[1]+b[3]))<=8 and a[2]<=b[0] and b[2]<=W*2,(a,b,'both segments must share one row without overlap')
 if width==390 and scale<=1.15:assert matching(tree,'ward-program-filter-dropdown',resource=True) is None,'390dp must show direct filter tabs'
 capture('verified-one-bar-'+str(width))
verify_one_bar()
choose_filter(1);check('0 programs','past-count');choose_filter(2);check('0 programs','archived-count');choose_filter(0);check('24 programs','upcoming-count')
top_page();tree=hierarchy(capture('programs-without-members-shortcut-'+str(width)))
assert matching(tree,'ward-program-list-actions',resource=True) is None,'Members shortcut must not be on Programs'
navigate('Members');check('Member directory','members-page');check('Synthetic Member','saved-member');capture('members-dedicated-page-'+str(width))
# Back navigation without active keyboard focus must go to Home.
top_page();sh('input','keyevent','4');time.sleep(.6);top_page();check('Ward Program Planner','back-dashboard-clean',scrollable=False)
navigate('Members');check('Member directory','members-return')
# Real directory add/search and cross-navigation: no program records changed.
top_page();field=find('Search or add a name','add-member');click_box(rect(field));sh('input','text','QA%sNew%sMember');time.sleep(.5);sh('input','keyevent','4');time.sleep(.5);tapv('Save','save-member')
check('QA New Member','member-saved');capture('members-added-'+str(width))
navigate('Programs');check('24 programs','post-members-count')
top_page();check('Attendance: 7','attendance-recorded',partial=True);check('Attendance: 0','attendance-zero',partial=True);check('Attendance: not recorded','attendance-unrecorded',partial=True);capture('attendance-strip-'+str(width))
# Actual program editor name input: bind the chosen field and chevron from
# the same accessibility anchor, not the first generic (possibly clipped)
# toggle on a multi-column tablet form.
def member_anchor(tag,role=None,expected_value=None):
 for i in range(20):
  tree=hierarchy(capture(f'{tag}-{width}-{i}'));direction=True;distance=260
  for anchor in tree.iter('node'):
   if anchor.get('resource-id')!='ward-member-anchor':continue
   field=next((n for n in anchor.iter('node') if n.get('resource-id')=='ward-member-input'),None)
   toggle=next((n for n in anchor.iter('node') if n.get('resource-id')=='ward-member-toggle'),None)
   if field is None or toggle is None:continue
   found=toggle.get('content-desc') or toggle.get('text') or ''
   if role is not None and found!=role:continue
   if expected_value is not None and field.get('text')!=expected_value:continue
   try:
    fx,fy,fr,fb=rect(field);tx,ty,tr,tb=rect(toggle)
    if visible(field) and visible(toggle) and fb-fy>=96 and tb-ty>=96 and fr-fx>=96 and tr-tx>=96:
     print('Observed member role',found,rect(field),rect(toggle),flush=True);return field,toggle,found
    if content_bounds:
     _,top,_,bottom=content_bounds
     if fy>=bottom-140:distance=max(160,fy-bottom+220);direction=True
     elif fb<=top+140:distance=max(160,top-fb+220);direction=False
   except (TypeError,ValueError):pass
  scroll(direction,distance)
 raise AssertionError('Cannot observe full member field and its chevron for '+tag+' '+str(role)+' '+str(expected_value))
top_page();card=find('ward-program-open','editor-open-member-picker',resource=True);assert 'QA Program 01' in (card.get('content-desc') or ''),'Expected first actual synthetic program';click_box(rect(card))
field,toggle,role=member_anchor('editor-member-input');click_box(rect(field))
sh('input','text','Syn');time.sleep(.7)
# Short landscape needs more room for touch selection after typing. Android
# Back dismisses only the IME, preserving the actual filtered picker.
if width>height and height<560:
 ime=sh('dumpsys','input_method')
 if re.search(r'(?:mInputShown|isInputViewShown)\s*=\s*true',ime,re.I):sh('input','keyevent','4');time.sleep(.7)
 tree=hierarchy(capture('landscape-ime-dismissed'));popup=matching(tree,'ward-member-suggestions',resource=True)
 if popup is None:tapv(role,'landscape-open-filtered-suggestions')
check('ward-member-suggestions','member-popup',resource=True,scrollable=False)
check('Synthetic Member','member-suggestion',scrollable=False);capture('member-picker-open-'+str(width))
tapv('Synthetic Member','select-member',scrollable=False)
field,toggle,_=member_anchor('selected-member-value',role,'Synthetic Member');capture('member-picker-selected-'+str(width))
click_box(rect(toggle))
selected=check('ward-member-selected','member-selected-check',resource=True,scrollable=True)
assert selected.get('selected')=='true' and selected.get('content-desc')=='Synthetic Member','Selected checkmark must represent the exact chosen member';capture('member-picker-checkmark-'+str(width))
tapv('Clear name','member-clear',scrollable=True)
field,toggle,_=member_anchor('manual-member-input',role);click_box(rect(field));sh('input','text','QA%sTyped%sName');time.sleep(.6)
if width>height and height<560:
 ime=sh('dumpsys','input_method')
 if re.search(r'(?:mInputShown|isInputViewShown)\s*=\s*true',ime,re.I):sh('input','keyevent','4');time.sleep(.7)
 tree=hierarchy(capture('landscape-manual-ime-dismissed'))
 if matching(tree,'ward-member-suggestions',resource=True) is None:tapv(role,'landscape-manual-filtered-suggestions')
tapv('Use as typed: QA Typed Name','manual-member-use',scrollable=True)
member_anchor('manual-name-saved',role,'QA Typed Name');capture('member-picker-manual-'+str(width))
top_page();tapv('Back','editor-context-back',forward=False);tree=hierarchy(capture('editor-back-programs-tab'));tab=matching(tree,'ward-bottom-list',resource=True);assert tab is not None and tab.get('selected')=='true','Editor Back must return to Programs';check('24 programs','editor-back-program-count');navigate('Members');check('QA New Member','existing-new-directory-name');check('Synthetic Member','original-directory-name')
# No manual names are silently added to saved directory. Assignment history
# can display the manual name, but Save-name action identifies it as unsaved.
check('Save name: QA Typed Name','manual-name-remains-unsaved')
navigate('Programs');check('24 programs','post-picker-program-count')
# Accessible card name includes title, date, status and attendance; the list
# may be below summary, scroll to the observed pagination control.
top_page();check('QA Program 01','first-program',partial=True)
check('1–6 of 24','range1');capture('pagination-page1-'+str(width))
tapv('ward-program-next','page2',resource=True)
top_page();check('QA Program 07','page2-first',partial=True);check('7–12 of 24','range2');capture('pagination-page2-'+str(width))
tapv('ward-program-next','page3',resource=True);tapv('ward-program-next','page4',resource=True);check('19–24 of 24','range4');capture('pagination-page4-'+str(width))
# Search must cover all 24, including records not on current page.
top_page();field=find('ward-program-search','search',resource=True);click_box(rect(field));sh('input','text','QA%sProgram%s01');time.sleep(.5);sh('input','keyevent','4');time.sleep(.5)
check('1 program','search-count');check('QA Program 01','search-one',partial=True);capture('search-one-'+str(width))
top_page();tapv('ward-program-search-clear','clear-search',resource=True)
# Clear explicitly dismisses IME; never inject Android Back here because stale
# IME flags on tablets can instead navigate away from Programs.
check('24 programs','search-restored');check('1–6 of 24','page-reset')
top_page();tapv('Program actions: QA Program 01','list-menu')
for action in ['Share','Edit','Conduct','Duplicate','Archive','Delete']:check(action,'list-action-'+action,scrollable=True)
capture('list-menu-stack-'+str(width));tapv('ward-program-sheet-close','list-menu-close',resource=True,scrollable=False)
top_page();tapv('ward-program-view-grid','grid',resource=True);verify_one_bar()
check('QA Program 01','grid-first',partial=True);capture('program-grid-'+str(width))
if scale>1.25:check('List layout for larger text','large-font-fallback',forward=False)
# Verify menu labels are present on actual card and Cancel leaves records intact.
tapv('Program actions: QA Program 01','program-menu')
for action in ['Share','Edit','Conduct','Duplicate','Archive','Delete']:check(action,'action-'+action,scrollable=True)
capture('grid-menu-stack-'+str(width));tapv('ward-program-sheet-close','menu-close',resource=True,scrollable=False)
top_page();tapv('Calendar','calendar-open');verify_one_bar()
check('Month planner','month-header');capture('month-calendar-'+str(width))
# Actual Android layout bounds of visible cells must be square; skip clipped cells.
# Measure fully exposed cells only: accessibility bounds of a partially
# scrolled bottom row are clipped, not its actual size. Scroll a little
# until a complete week is rendered (the first week can have blank cells).
for attempt in range(8):
 tree=hierarchy(capture('square-calendar-'+str(width)+'-'+str(attempt)))
 scrolls=[rect(n) for n in tree.iter('node') if n.get('scrollable')=='true' and n.get('bounds')]
 scrolls=[b for b in scrolls if b[2]>b[0] and b[3]>b[1]]
 viewport=max(scrolls,key=lambda b:(b[2]-b[0])*(b[3]-b[1]),default=(0,48,W*2,H*2-96))
 cells=[rect(n) for n in tree.iter('node') if visible(n) and 'ward-month-day-' in (n.get('resource-id') or '')]
 cells=[b for b in cells if b[1]>viewport[1]+2 and b[3]<viewport[3]-2]
 if len(cells)>=7:
  assert all(abs((x2-x)-(y2-y))<=3 for x,y,x2,y2 in cells),('fully visible day cell is not square',cells)
  capture('verified-square-calendar-'+str(width));break
 x=(viewport[0]+viewport[2])//2;a=int(viewport[1]+(viewport[3]-viewport[1])*.83);b=int(viewport[1]+(viewport[3]-viewport[1])*.57)
 sh('input','swipe',str(x),str(a),str(x),str(b),'350')
else:raise AssertionError(('calendar has fewer than seven visible full day cells',cells))
today=datetime.date.today();target=datetime.date.fromisoformat(meta['day'])
# The fixture starts one day ahead, so month navigation is exercised if needed.
if (today.year,today.month)!=(target.year,target.month):
 tapv('Next month','target-month')
tapv('ward-month-day-'+meta['day'],'select-day',resource=True)
check('2 programs','agenda-count',forward=not (width>=768 and width>height))
# On the landscape two-column calendar, clicking a late-month date scrolls the
# selected-date count above the top edge. In the captured failed run both QA
# cards were visible, the correct day was selected, but the count text had
# reversed clipping bounds [1533,48][1656,43]. Scroll backward to actually
# expose the exact count before reading the cards; do not accept clipped text.
capture('selected-date-count-'+str(width))
check('QA Program 01','agenda-first',partial=True);capture('agenda-first-'+str(width))
check('QA Program 02','agenda-second',partial=True);capture('agenda-second-'+str(width))
top_page();tapv('Next month','forward-month');capture('next-month-'+str(width))
top_page();tapv('Previous month','back-month');
# Previous month returns to the preserved selected day, possibly with its row
# partly clipped. Use exact clipped-target location and bounded reverse search.
try:tapv('ward-month-day-'+meta['day'],'return-day',resource=True,retries=5)
except AssertionError:tapv('ward-month-day-'+meta['day'],'return-day-reverse',resource=True,forward=False,retries=12)
check('2 programs','agenda-again',forward=not (width>=768 and width>height));capture('selected-date-return-'+str(width))
top_page();tapv('Today','today',scrollable=True);capture('calendar-today-'+str(width))
# Verify data persists after a normal app relaunch.
content_bounds=None;sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes()
navigate('Members');check('QA New Member','persisted-member');check('Synthetic Member','persisted-existing-member');capture('persisted-members-'+str(width))
top_page();sh('input','keyevent','4');time.sleep(.6);top_page();check('Ward Program Planner','back-dashboard-after-relaunch',scrollable=False)
navigate('Programs');check('24 programs','persisted-count');capture('persisted-programs-'+str(width))
# Theme parity and footer location on the actual fixed destination shell.
navigate('Settings');check('Stored locally · Unofficial app','settings-attribution');capture('settings-attribution-'+str(width));top_page();tapv('ward-appearance-dark','nav-review-dark',resource=True);time.sleep(.5)
navigate('Home');capture('dark-home-nav-'+str(width));navigate('Programs');check('24 programs','dark-programs-count');capture('dark-programs-nav-'+str(width));navigate('Members');check('QA New Member','dark-member-retained');capture('dark-members-nav-'+str(width));navigate('Settings');capture('dark-settings-nav-'+str(width));top_page();tapv('ward-appearance-light','nav-review-light',resource=True)
print('PASS actual Android UI: imported 24 synthetic programs, all 4 pages, search across previous page, grid/list, action menu, full month agenda and relaunch persistence',width,scale,flush=True)
