"""Exact Android compact Preview toolbar before/after; synthetic only."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
name=f'preview-{W}'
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

def actual_toolbar(suffix):
 t=snap(suffix)
 labels=['Language · English','Paper size · A4','Half page','Share','Print / PDF','Program design']
 rects={}
 for caption in labels:
  found=nodes(t,caption)
  assert found,caption+' absent: '+str(namespace['labels'](t))
  rects[caption]=tuple(map(int,re.findall(r'\d+',found[0].get('bounds',''))))
 cy=lambda b:(b[1]+b[3])/2
 centers=sorted(cy(v) for v in rects.values())
 clusters=[]
 for y in centers:
  if not clusters or abs(y-clusters[-1][0])>22:clusters.append([y])
  else:clusters[-1].append(y)
 expected=6 if W>=680 else 2 if W<350 else 3
 assert len(clusters)==6//expected,(W,rects,clusters)
 assert all(len(group)==expected for group in clusters),(W,rects,clusters)
 print('ACTUAL PREVIEW TOOLBAR',W,rects,'rows',len(clusters),flush=True)
 capture(name+'-'+suffix)
def chosen(label_):
 t=snap('selection-check')
 n=nodes(t,label_)
 assert n,label_;return n[0]
# Baseline released version. Do not modify existing user's data.
start_home('baseline/v027.apk',W,H,1.3 if W==320 else 1)
click('Sacrament Meeting','old-program');click('Preview','old-preview',False)
capture(name+'-before-handout')
click('Script','old-script',False);capture(name+'-before-script')
click('Agenda','old-agenda',False);capture(name+'-before-agenda')
# Fresh isolated draft starts with same approved original design.
start_home('out/Ward-Planner-React-Native.apk',W,H,1.3 if W==320 else 1)
click('Sacrament Meeting','new-program');click('Preview','new-preview',False)
actual_toolbar('after-handout')
click('Script','new-script',False);actual_toolbar('after-script')
click('Agenda','new-agenda',False);actual_toolbar('after-agenda')
click('Handout','new-handout',False)
click('Paper size · A4','paper-size',False);click('Letter','letter',False)
assert nodes(snap('letter-selected'),'Paper size · Letter')
capture(name+'-letter')
click('Paper size · Letter','papersize-restore',False);click('A4','a4',False)
click('Half page','half-on',False)
assert chosen('Half page').get('checked')=='true','half-page switch not checked'
capture(name+'-half-page')
click('Half page','half-off',False)
assert chosen('Half page').get('checked')=='false'
click('Program design','design-open',False);capture(name+'-design-open')
click('Classic single','frame-choice');assert chosen('Classic single').get('selected')=='true'
click('Original leaves','frame-restore');assert chosen('Original leaves').get('selected')=='true'
top();click('Program design','design-close',False)
click('Share','share-open',False);capture(name+'-share-panel')
click('Copy text','copy-text');capture(name+'-share-copy')
top();click('Close','share-close',False)
click('Print / PDF','print-open',False);time.sleep(2.5);p=capture(name+'-android-print')
focus=sh('dumpsys','activity','activities')
assert any(('com.android.printspooler' in line or 'PrintActivity' in line) and ('mResumedActivity' in line or 'topResumedActivity' in line) for line in focus.splitlines()),'Android print UI not observed'
sh('input','keyevent','4');time.sleep(.7)
actual_toolbar('after-print-return')
click('Language · English','output-language',False);click('Bikol (Bicolano)','choose-bikol',False)
assert nodes(snap('bikol-output-selected'),'Language · Bikol (Bicolano)')
capture(name+'-bikol-handout')
click('Script','bikol-script',False);check_text('Inaabiabi','bikol-script-output')
top();capture(name+'-bikol-toolbar')
# Switch UI itself to Bikol, not only the document. The visual Half label
# must have both words and enough height in a fresh actual native view.
click('Language — English','globe-english',False);click('Bikol (Bicolano)','globe-bikol',False)
top();localized=snap('bikol-ui-toolbar')
half_labels=[n for n in localized.iter('node') if n.get('resource-id','').endswith('ward-preview-half-label') and visible(n)]
assert half_labels and '½ pahina'==' '.join(half_labels[0].get('text','').split()),[n.attrib for n in half_labels]
capture(name+'-bikol-localized-half-label')
print('PASS actual before/after preview toolbar, all formats, A4/Letter, half switch, original design selection/restore, Share+Copy, Android Print, Bikol outputs',W,flush=True)
