"""Native Attendance highlight and real synthetic zero/nonzero upgrade; no real data."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
name=f'attendance-{W}'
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
  f=next((n for n in nodes(t,caption) if n.get('class')=='android.widget.EditText'),None)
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

def route(menu,route_label,suffix):
 top();click(menu,suffix+'-menu',False);click(route_label,suffix+'-route',False)
def programs(suffix):route('Navigation menu','Programs',suffix)
def dashboard(suffix):route('Navigation menu','Dashboard',suffix)
def summary(total,recorded,programs_count,suffix,bik=False):
 a=('Kabuuang bilang kan nagtambong' if bik else 'Total attendances')+': '+str(total)
 b=f'{recorded}/{programs_count} '+('programang nairekord' if bik else 'programs recorded')
 for i in range(10):
  t=snap(suffix+'-'+str(i));ls=namespace['labels'](t)
  if any(a in x for x in ls) and any(b in x for x in ls):
   capture(name+'-'+suffix)
   print('OBSERVED ACTUAL ATTENDANCE',W,total,recorded,programs_count,'Bikol' if bik else 'English',flush=True);return
  scroll()
 raise AssertionError('Attendance count/ratio absent: '+a+' / '+b+' among '+str(ls))
def new_program(value,suffix):
 dashboard(suffix+'-home');click('Sacrament Meeting',suffix+'-new')
 if value is not None:enter_field('Attendance (actual headcount)',str(value))
 top();click('Back',suffix+'-save',False);programs(suffix+'-programs')
start_home('baseline/v027.apk',W,H,1.3 if W==320 else 1)
programs('baseline-programs');capture(name+'-before-empty')
# Record a real numeric zero on an existing synthetic program in released APK.
click('Edit','baseline-edit');enter_field('Attendance (actual headcount)','0');top();click('Back','baseline-save',False);programs('baseline-recorded')
capture(name+'-before-zero')
# Upgrade in place, never clear the synthetic existing record.
upgrade('out/Ward-Planner-React-Native.apk')
programs('draft-programs');summary(0,1,1,'after-zero')
new_program(7,'nonzero');summary(7,2,2,'after-nonzero')
new_program(None,'blank');summary(7,2,3,'after-partial')
top();click('Past','past-filter',False);summary(0,0,0,'after-empty-past')
top();click('Archived','archived-filter',False);summary(0,0,0,'after-empty-archived')
top();click('Upcoming','upcoming-filter',False);summary(7,2,3,'after-filter-restored')
top();click('Language — English','switch-language',False);click('Bikol (Bicolano)','choose-bikol',False)
route('Menu sa paglibot','Mga programa','bikol-programs');summary(7,2,3,'after-bikol',True)
print('PASS actual attendance highlight zero/nonzero/blank; original record retained through upgrade, filter denominator and Bikol labels',W,flush=True)
