"""Exercise a release APK on a clean synthetic Android emulator.
Recover only from the emulator's Quickstep/launcher ANR, never app failures.
"""
import subprocess as sp, time, pathlib, xml.etree.ElementTree as ET, re, csv, io
path=pathlib.Path("screens")
path.mkdir(exist_ok=True)
PKG='com.angelocaringal.wardplanner.nativepreview'
ACTIVITY=PKG+'/.MainActivity'
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT,timeout=35)
def shell(*args):return adb("shell",*args).decode()
capture_source={}
def ocr_tree(k):
 # Fast visual observation on continuously updated timer screens; bounds are
 # derived from the current screenshot, never the old accessibility dump.
 png=path/(k+'.png')
 png.write_bytes(adb('exec-out','screencap','-p'))
 raw=sp.check_output(['tesseract',str(png),'stdout','--psm','11','tsv'],stderr=sp.DEVNULL,timeout=30).decode()
 (path/(k+'.ocr.tsv')).write_text(raw)
 root=ET.Element('hierarchy')
 groups={}
 def add(text,rect,confidence):
  if not text:return
  x,y,X,Y=rect
  ET.SubElement(root,'node',{'text':text,'content-desc':'','bounds':f'[{x},{y}][{X},{Y}]','confidence':str(confidence),'source':'fresh-screenshot-ocr'})
 for row in csv.DictReader(io.StringIO(raw),delimiter='\t'):
  text=(row.get('text') or '').strip()
  conf=float(row.get('conf') or -1)
  if row.get('level')!='5' or not text or conf<40:continue
  x,y,w,h=(int(row[k]) for k in ['left','top','width','height'])
  box=(x,y,x+w,y+h)
  add(text,box,conf)
  key=(row['page_num'],row['block_num'],row['par_num'],row['line_num'])
  groups.setdefault(key,[]).append((text,box,conf))
 for line in groups.values():
  if len(line)<2:continue
  add(' '.join(e[0] for e in line),(min(e[1][0] for e in line),min(e[1][1] for e in line),max(e[1][2] for e in line),max(e[1][3] for e in line)),min(e[2] for e in line))

 # Tesseract's sparse-text mode may omit white-on-blue labels. For the
 # live prompter, anchor to the recognized Sections control, identify the
 # actual dark-blue rectangular control in the same row, and OCR its
 # contrast-normalized pixels at 3x. Never tap a guessed coordinate.
 sections=next((el for el in root.iter('node') if el.get('text','').casefold()=='sections'),None)
 if sections is not None:
  from PIL import Image, ImageOps
  img=Image.open(png).convert('RGB')
  x1,y1,x2,y2=map(int,re.findall(r'\d+',sections.get('bounds')))
  w,h=img.size
  def blue(x,y):
   r,g,b=img.getpixel((x,y))
   return abs(r-25)<=11 and abs(g-81)<=12 and abs(b-118)<=14
  # Sample several rows above the label's center where the filled button
  # background is uninterrupted by its text; find the actual blue segment.
  best=None
  for yy in range(max(0,y1-28),min(h,y1+1),3):
   start=None
   for xx in range(0,min(w,x1)):
    hit=blue(xx,yy)
    if hit and start is None:start=xx
    if (not hit or xx==min(w,x1)-1) and start is not None:
     end=xx if not hit else xx+1
     if end-start>45 and (best is None or end-start>best[2]-best[0]):best=(start,yy,end)
     start=None
  if best:
   left,yy,right=best
   sample=left+min(14,(right-left)//5)
   top=yy
   while top>0 and blue(sample,top-1):top-=1
   bottom=yy+1
   while bottom<h and blue(sample,bottom):bottom+=1
   if bottom-top>35:
    pad=10
    inner=(left+pad,top+pad,right-pad,bottom-pad)
    if inner[2]>inner[0] and inner[3]>inner[1]:
     crop=ImageOps.invert(img.crop(inner).convert('L')).point(lambda p:0 if p<128 else 255)
     crop=crop.resize((crop.width*3,crop.height*3))
     crop=ImageOps.expand(crop,border=20,fill=255)
     output=path/(k+'-button-contrast.png');crop.save(output)
     result=sp.check_output(['tesseract',str(output),'stdout','--psm','7','tsv'],stderr=sp.DEVNULL,timeout=30).decode()
     (path/(k+'-button-contrast.tsv')).write_text(result)
     for r in csv.DictReader(io.StringIO(result),delimiter='\t'):
      label=(r.get('text') or '').strip()
      conf=float(r.get('conf') or -1)
      if label.casefold() in ('scroll','pause') and conf>=60:
       add(label,(left,top,right,bottom),conf)
       print('Fresh contrasted OCR',label,conf,(left,top,right,bottom),flush=True)
 # Check the actual small font controls separately at 4x contrast. Sparse
 # OCR commonly misses A+ while recognizing A−. Anchor to the observed minus
 # glyph, identify real dark pixel clusters in that same row, then OCR each.
 minus=next((el for el in root.iter('node') if el.get('text','') in ('A-','A−')),None)
 if minus is not None:
  from PIL import Image, ImageOps
  img=Image.open(png).convert('RGB')
  mx1,my1,mx2,my2=map(int,re.findall(r'\d+',minus.get('bounds')))
  width,height=img.size
  ylo=max(0,my1-8);yhi=min(height,my2+8)
  groups=[];start=None
  for xx in range(mx2+8,min(width//2,mx2+int(width*.35))):
   dark=sum(1 for yy in range(ylo,yhi) if max(img.getpixel((xx,yy)))<175)
   if dark>=2 and start is None:start=xx
   if (dark<2 or xx==min(width//2,mx2+int(width*.35))-1) and start is not None:
    end=xx if dark<2 else xx+1
    if groups and start-groups[-1][1]<10:groups[-1]=(groups[-1][0],end)
    else:groups.append((start,end))
    start=None
  for x1,x2 in groups:
   if x2-x1<12:continue
   crop=img.crop((max(0,x1-7),ylo,min(width,x2+7),yhi)).convert('L').point(lambda v:0 if v<180 else 255)
   crop=crop.resize((crop.width*4,crop.height*4))
   crop=ImageOps.expand(crop,border=20,fill=255)
   file=path/(k+'-font-control-'+str(x1)+'.png');crop.save(file)
   data=sp.check_output(['tesseract',str(file),'stdout','--psm','7','-c','tessedit_char_whitelist=A+-', 'tsv'],stderr=sp.DEVNULL,timeout=30).decode()
   for item in csv.DictReader(io.StringIO(data),delimiter='\t'):
    label=(item.get('text') or '').strip();confidence=float(item.get('conf') or -1)
    if label=='A+' and confidence>=30:
     add(label,(x1,ylo,x2,yhi),confidence);break
 capture_source[k]='fresh screenshot OCR'
 (path/(k+'.xml')).write_text(ET.tostring(root,encoding='unicode'))
 return root
def snap(k):
 time.sleep(0.6)
 dynamic=k.startswith(('conduct','teleprompter','scrolling','paused','sections','edit-conduct-after','back-to-conduct'))
 if dynamic and any(x in k for x in ('scroll','pause','teleprompter')):return ocr_tree(k)
 # Delete previous dump so a timer/ANR/idle failure can never serve stale XML.
 shell('rm','-f','/data/local/tmp/ward-window.xml')
 try:
  result=sp.check_output(['adb','shell','uiautomator','dump','/data/local/tmp/ward-window.xml'],stderr=sp.STDOUT,timeout=15).decode()
  if 'dumped to' not in result.lower():raise AssertionError(result.strip())
  xml=shell('cat','/data/local/tmp/ward-window.xml')
  tree=ET.fromstring(xml)
 except (sp.TimeoutExpired,sp.CalledProcessError,ET.ParseError,AssertionError) as err:
  print('Fresh XML unavailable, using screenshot OCR:',str(err),flush=True)
  return ocr_tree(k)
 (path/(k+'.png')).write_bytes(adb('exec-out','screencap','-p'))
 (path/(k+'.xml')).write_text(xml)
 capture_source[k]='fresh accessibility XML'
 return tree
def nodes(tree):
 return list(tree.iter('node'))
def labels(tree):
 return [v for n in nodes(tree) for v in (n.get('text'),n.get('content-desc')) if v]
def click(el):
 x,y,X,Y=map(int,re.findall(r'\d+',el.get('bounds')))
 shell('input','tap',str((x+X)//2),str((y+Y)//2))
def find(tree,label):
 return next((n for n in nodes(tree) if any(label.casefold()==(v or '').strip().casefold() for v in [n.get('text'),n.get('content-desc')])),None)
def recover_launcher(tree,k):
 texts=labels(tree)
 if any("Quickstep isn't responding" in s for s in texts):
  (path/(k+'-launcher-anr.png')).write_bytes(adb('exec-out','screencap','-p'))
  close=find(tree,'Close app')
  assert close is not None,'Quickstep ANR shown without close control'
  click(close)
  time.sleep(2)
  print('Dismissed Android emulator Quickstep ANR (not Ward Planner)',flush=True)
  print(shell('am','start','-W','-n',ACTIVITY))
  time.sleep(2)
  return True
 if any("isn't responding" in s or "keeps stopping" in s for s in texts):
  raise AssertionError('Unexpected app/system crash dialog: '+str(texts))
 return False
def tap(label,k,startup=False):
 for retry in range(12 if startup else 9):
  tree=snap(k)
  if recover_launcher(tree,k):
   continue
  el=find(tree,label)
  if el is not None:
   click(el)
   return
  if not shell('pidof '+PKG+' || true').strip():
   raise AssertionError('Planner process stopped while looking for '+label)
  if startup:
   if retry in [2,5,8]:
    print(shell('am','start','-W','-n',ACTIVITY))
   time.sleep(1.6)
  else:
   # The 390dp profile is configured at a reduced physical pixel density.
   shell('input','swipe','390','1350','390','550','350')
 raise AssertionError('Missing control '+label+'; last labels: '+str(labels(tree)))
def transition(label,k,expected):
 # Some Android Modal/ScrollView transitions may expose their accessibility
 # tree before input has settled; re-check the expected screen after one tap.
 tap(label,k)
 time.sleep(2)
 for attempt in range(2):
  tree=snap(k+'-after')
  if recover_launcher(tree,k):
   if attempt==0:continue
   raise AssertionError('Emulator launcher interrupted '+label)
  if find(tree,expected) is not None:return
  if attempt==0 and find(tree,label) is not None:
   if not shell('pidof '+PKG+' || true').strip():raise AssertionError('Planner process stopped')
   print('Navigation did not settle; retrying visible '+label+' once',flush=True)
   click(find(tree,label))
   time.sleep(2)
   continue
  raise AssertionError('After '+label+' expected '+expected+'; labels '+str(labels(tree)))
import os, json, hashlib, sys, signal
W=int(os.environ.get('AUDIT_WIDTH','390'))
H=int(os.environ.get('AUDIT_HEIGHT','844'))
SCALE=os.environ.get('AUDIT_SCALE','1.0')
detail=os.environ.get('AUDIT_DETAIL','core')=='full'
results=[]
sequence=0
def capture(name):
 global sequence
 sequence+=1
 key=f'{sequence:03d}-'+re.sub(r'[^a-zA-Z0-9._-]+','-',name)
 # dynamic route markers must precede sequence for OCR.
 if name.startswith(('conduct','teleprompter','sections')):
  key=name.split('-')[0]+'-'+key
 t=snap(key)
 shown=labels(t)
 results.append({'state':name,'file':key+'.png','labels':shown,'observation':capture_source.get(key)})
 print('CAPTURE',name,shown[:30],flush=True)
 return t
def swipe(forward=True):
 x=W
 a,b=int(H*1.55),int(H*.50)
 if not forward:a,b=b,a
 shell('input','swipe',str(x),str(a),str(x),str(b),'420')
def match(t,label,partial=False):
 candidates=[]
 q=label.casefold()
 for node in nodes(t):
  for value in (node.get('text'),node.get('content-desc')):
   if value and (value.strip().casefold()==q or (partial and q in value.casefold())) and node.get('bounds'):
    bounds=list(map(int,re.findall(r'\d+',node.get('bounds'))))
    if len(bounds)==4 and bounds[2]>bounds[0] and bounds[3]>bounds[1]:
     candidates.append(node);break
 clickable=next((n for n in candidates if n.get('clickable')=='true'),None)
 return clickable if clickable is not None else (candidates[0] if candidates else None)
def press(label,name,partial=False,scroll=True,up=True):
 # Capture each distinct viewport; stop after bounded movement.
 for i in range(14 if scroll else 2):
  t=capture(f'{name}-find-{i}')
  if recover_launcher(t,name):continue
  el=match(t,label,partial)
  if el is not None:
   click(el);time.sleep(.9);return
  if not shell('pidof '+PKG+' || true').strip():raise RuntimeError('App stopped')
  if scroll:swipe_observed(t,up if i<10 else not up)
  else:time.sleep(.6)
 raise RuntimeError('Control not visible: '+label)
def go(label,name,expected,partial=False,scroll=True):
 press(label,name,partial=partial,scroll=scroll)
 t=capture(name+'-opened')
 if match(t,expected,True) is None:
  raise RuntimeError('Unverified route '+name+' expected '+expected)
 return t
def back(name):
 shell('input','keyevent','4');time.sleep(.9);return capture(name)
def top(name):
 for _ in range(4):swipe(False)
 return capture(name)
def home():
 shell('am','force-stop',PKG)
 print(shell('am','start','-W','-n',ACTIVITY),flush=True)
 time.sleep(2)
 for attempt in range(5):
  t=capture('startup')
  if recover_launcher(t,'startup'):continue
  g=match(t,'Got it')
  if g is not None:
   click(g);time.sleep(.8);t=capture('dashboard')
  if any(match(t,l,True) is not None for l in ['Ward Program Planner','Quick start','Sacrament Meeting']):return
  time.sleep(1)
 raise RuntimeError('Dashboard unavailable')
def group_timeout(signum,frame):
 raise TimeoutError('Bounded QA group exceeded 12 minutes')
signal.signal(signal.SIGALRM,group_timeout)
def group(name,fn):
 signal.alarm(720)
 try:fn();results.append({'group':name,'status':'captured'})
 except Exception as err:
  print('BLOCKED',name,type(err).__name__,str(err),flush=True)
  results.append({'group':name,'status':'blocked','reason':str(err)})
  try:capture('blocked-'+name)
  except Exception:pass
 finally:
  signal.alarm(0)
  (path/'audit.json').write_text(json.dumps(results,indent=2))
def rect(el):
 return list(map(int,re.findall(r'\d+',el.get('bounds',''))))
def swipe_observed(tree,forward=True):
 # Use the actual smallest visible scroll container, especially the Add item
 # dialog. A whole-screen swipe can start outside a constrained modal.
 containers=[]
 for node in nodes(tree):
  if node.get('scrollable')=='true' and node.get('bounds'):
   b=rect(node)
   if len(b)==4 and b[2]-b[0]>100 and b[3]-b[1]>100:
    containers.append(b)
 if containers:
  x,y,X,Y=min(containers,key=lambda b:(b[2]-b[0])*(b[3]-b[1]))
  middle=(x+X)//2;a=y+int((Y-y)*.80);b=y+int((Y-y)*.20)
  if not forward:a,b=b,a
  shell('input','swipe',str(middle),str(a),str(middle),str(b),'450')
 else:swipe(forward)
def editor():
 home()
 go('Sacrament Meeting','sacrament-editor','Preview & print')
def navigation():
 home()
 press('Programs','programs',scroll=False);capture('programs-page')
 for l in ['Past','Archived','Upcoming']:
  press(l,'programs-'+l.lower());capture('programs-'+l.lower()+'-open')
 press('Calendar','calendar');capture('calendar-open');swipe();capture('calendar-lower')
 top('programs-top')
 press('Members','members');capture('directory-open');swipe();capture('directory-lower')
 top('directory-top')
 press('Templates','templates',scroll=False);capture('templates-page');swipe();capture('templates-lower')
 top('templates-top')
 press('Settings','settings',scroll=False);capture('settings-page');swipe();capture('settings-lower')
def agenda():
 editor()
 for i in range(6 if detail else 3):
  swipe();capture(f'editor-scroll-{i+1}')
 top('editor-top')
 press('Program order','editor-program-order',partial=True)
 capture('agenda-order')
 press('Welcome','agenda-item',partial=True);capture('agenda-item-expanded')
 if detail:
  press('Advanced options','agenda-advanced',partial=True);capture('agenda-advanced-open')
def preview():
 editor()
 go('Preview & print','preview','Print / PDF')
 for label in ['Script','Agenda','Handout']:
  press(label,'preview-'+label.lower());capture('preview-'+label.lower()+'-open')
 press('Program design','preview-design');capture('preview-design-open');swipe();capture('preview-design-lower')
 if detail:
  top('preview-top')
  press('Print / PDF','preview-print');time.sleep(1.8);capture('android-print-dialog');back('preview-return')
def share():
 editor()
 go('Share','share','Close')
 capture('share-handout')
 for _ in range(2):swipe();capture('share-lower')
 if detail:
  top('share-top')
  press('Conductor script','share-script',partial=True,scroll=True);capture('share-script-open')
def conduct():
 editor()
 go('Conduct','conduct','Teleprompter')
 capture('conduct-timer')
 press('Teleprompter','conduct-open',scroll=True);capture('teleprompter-default')
 press('Scroll','teleprompter-scroll',scroll=True);time.sleep(1.5);capture('teleprompter-scrolling')
 press('Pause','teleprompter-pause',scroll=False);capture('teleprompter-paused')
 press('Sections','teleprompter-sections',scroll=True);capture('sections-list')
TYPES=['Sacrament Meeting','Fast & Testimony','Ward Activity','Devotional','Custom Program','Baptismal Service','Youth Activity','Relief Society','Elders Quorum','Primary','Fireside']
def template(label):
 home()
 press('Templates','template-nav',scroll=False)
 press(label,'template-'+label.replace(' ','-').replace('&','and'))
 capture('editor-'+label.replace(' ','-').replace('&','and'));swipe();capture('editor-'+label.replace(' ','-').replace('&','and')+'-lower')
def backup():
 home()
 press('Settings','settings-nav',scroll=False)
 press('Download backup','backup-download');capture('backup-system-picker');back('settings-after-backup')
 press('Restore backup','restore-picker',partial=True);capture('restore-system-picker');back('settings-after-restore')

def show_raw(name):
 # Screenshot is taken immediately, before any idle-sensitive accessibility call.
 f=path/(name+'.png');f.write_bytes(adb('exec-out','screencap','-p'))
 results.append({'state':name,'file':f.name,'observation':'raw Android screen'})
 print('RAW',name,flush=True)
def key(*keys):
 for k in keys:shell('input','keyevent',k)
def type_text(value):
 shell('input','text',value)
def assert_alive():
 assert shell('pidof '+PKG+' || true').strip(),'Planner process stopped'
def present(t,label,partial=False):return match(t,label,partial) is not None
def press_one(labels_,name,partial=False):
 t=capture(name+'-options')
 for label in labels_:
  el=match(t,label,partial)
  if el is not None:
   click(el);time.sleep(1);return label
 raise RuntimeError('None of '+str(labels_)+' in actual screen '+str(labels(t)))
def error_dialog(t):
 return present(t,'Ward Planner',True) and present(t,'OK',True) and any('rejected' in x.lower() or 'error' in x.lower() or 'exception' in x.lower() for x in labels(t))
def capture_pdf(name,required=True):
 files=shell("find /sdcard/Download /sdcard/Documents -type f -iname '*.pdf' 2>/dev/null || true")
 print('PDF inventory:',files,flush=True)
 found=0
 for item in files.splitlines():
  if item.endswith('.pdf'):
   dest=path/(name+'-'+pathlib.Path(item).name)
   adb('pull',item,str(dest))
   assert dest.read_bytes()[:5]==b'%PDF-','Invalid PDF header'
   pdftext=sp.check_output(['pdftotext',str(dest),'-'],stderr=sp.STDOUT).decode().strip()
   assert 'Sacrament Meeting' in pdftext, 'PDF content missing program title'
   assert 'Attendance: 10' in pdftext,'PDF content missing recorded attendance'
   (dest.with_suffix('.txt')).write_text(pdftext)
   results.append({'state':name,'pdf':dest.name,'bytes':dest.stat().st_size})
   found+=1
 if required and not found:raise RuntimeError('No generated PDF found in synthetic emulator export locations')
 return found
def attendance():
 editor()
 press('Not recorded','attendance-field',partial=True)
 type_text('10');key('4');time.sleep(.5)
 capture('attendance-recorded')
 top('editor-with-attendance')
def edit_text(label,value,clear=False):
 # Locate the actual editable widget instead of tapping its label.
 for i in range(9):
  t=capture('field-'+label.replace(' ','-')+'-'+str(i))
  q=label.casefold()
  field=next((n for n in nodes(t) if 'EditText' in n.get('class','') and any(q in (n.get(k) or '').casefold() for k in ('text','content-desc','hint'))),None)
  if field is not None:
   click(field);time.sleep(.5)
   if clear:shell('input','keyevent','KEYCODE_MOVE_END',*(['KEYCODE_DEL']*40))
   if value:type_text(value.replace(' ','%s'))
   time.sleep(.5);key('4');capture('field-'+label.replace(' ','-')+'-updated');return
  swipe(True)
 raise RuntimeError('Editable field unavailable '+label)
def assert_present(name,label,partial=True):
 t=capture(name)
 if not present(t,label,partial):raise RuntimeError('Expected '+label+' not visible in '+name)
 return t
def programs():
 home()
 press('Programs','program-list-nav',scroll=False)
 press('Calendar','calendar-open')
 press('Next week','calendar-next',scroll=False);capture('calendar-next-week')
 press('Previous week','calendar-prev',scroll=False);capture('calendar-prev-week')
 press('Calendar','calendar-close')
 top('programs-top-after-calendar')
 press('Members','directory-toggle')
 edit_text('Search or add a name','QA Member')
 press('Save','directory-save');capture('directory-added')
 top('directory-before-close');press('Members','directory-close',scroll=True)
 press('Upcoming','program-upcoming');capture('program-upcoming')
 press('Menu','program-menu',partial=False)
 press('Duplicate','program-duplicate',scroll=False);capture('program-duplicate-editor')
 press('Back','program-back',scroll=False);press('Programs','programs-return',scroll=False)
 press('Menu','program-menu-archive')
 press('Archive','program-archive',scroll=False)
 t=capture('archive-confirmation')
 if present(t,'OK'):press('OK','archive-confirm',scroll=False)
 press('Archived','program-archived');archived=capture('archived-list')
 if not present(archived,'Restore'):press('Menu','archived-menu')
 press('Restore','restore-program',scroll=True,up=False)
 t=capture('restore-result')
 if present(t,'OK'):press('OK','restore-confirm',scroll=False)
 press('Upcoming','program-restored-return');capture('program-restored')
 # Demonstrate destructive confirmation without removing even synthetic
 # fixture until explicit test of confirmed delete in another isolated flow.
 press('Menu','program-menu-delete');press('Delete','program-delete',scroll=False)
 assert_present('delete-confirmation','Cancel',False)
 press('Cancel','delete-cancel',scroll=False);capture('delete-cancelled')
def forms():
 editor()
 edit_text('Title','QA Sacrament Meeting')
 edit_text('Ward / Branch','QA Ward')
 edit_text('Stake / District','QA Stake')
 edit_text('Location','QA Chapel')
 edit_text('Meeting length (min)','45',True)
 edit_text('Attendance (actual headcount)','0',True)
 # Save and reload route with 0 distinct from blank; then record 10.
 top('editor-before-attendance-check')
 press('Back','forms-back',scroll=False);press('Programs','forms-list',scroll=False)
 capture('forms-list-saved');press('Edit','forms-reopen')
 edit_text('Attendance (actual headcount)','10',True)
 top('editor-form-top')
 # Open language/script style chooser and use a visible option.
 press('Script style','script-style-picker',partial=True)
 press('Brief','script-style-brief',scroll=False)
 capture('script-style-brief-selected')
 press('Script style','script-style-picker-again',partial=True,scroll=True)
 press('Reflective','script-style-reflective',scroll=False)
 # Add details, expand existing item, and operate control buttons.
 top('forms-role-top');edit_text('Presiding','QA Presider')
 top('forms-agenda-top')
 press('Welcome','agenda-welcome',partial=True)
 press('Edit this line','agenda-custom-line')
 edit_text('Custom script','QA custom wording',True)
 press('Restore automatic script','agenda-reset-script',partial=False,up=False)
 t=capture('agenda-reset-confirmation')
 if present(t,'OK'):press('OK','agenda-restore-confirm',scroll=False)
 # Hide and advanced options are synthetic only.
 press('Advanced options','agenda-advanced-controls',partial=True)
 capture('agenda-advanced-expanded')
 # Date/time controls exercised independently so failures are attributable.
def date_time_invitation():
 editor()
 t=capture('date-time-editor')
 # Date button and time button discovered from their actual current labels.
 for _ in range(6):
  d=next((x for x in labels(t) if re.fullmatch(r'\d{4}-\d{2}-\d{2}',x)),None)
  if d:break
  swipe();t=capture('date-picker-find')
 if not d:raise RuntimeError('Program date control not found')
 press(d,'date-picker-native',scroll=False);capture('date-picker-open')
 press_one(['CANCEL','Cancel'],'date-picker-cancel',partial=False)
 t=capture('time-picker-find')
 tm=next((x for x in labels(t) if re.fullmatch(r'\d{2}:\d{2}',x)),None)
 if tm is None:swipe();t=capture('time-picker-lower');tm=next((x for x in labels(t) if re.fullmatch(r'\d{2}:\d{2}',x)),None)
 if tm:
  press(tm,'time-picker-native',scroll=True);capture('time-picker-open')
  press_one(['CANCEL','Cancel'],'time-picker-cancel',partial=False)
 else:raise RuntimeError('Time picker button not visible')
 top('invitation-agenda-start')
 press('Opening prayer','invitation-opening-prayer',partial=True)
 edit_text('Opening prayer led by','QA Volunteer')
 press('Draft invitation','invite-draft');capture('invite-draft-body')
 press('Copy','invite-copy',scroll=True);capture('invite-copied')
 # Android share sheet may be opened, then cancelled; no message sent.
 press('Share','invite-share',scroll=True);capture('invite-share-chooser')
 key('4');time.sleep(.6)
def item_template():
 editor()
 press('Add item','agenda-add-item',partial=True)
 press('Custom item','agenda-add-custom',scroll=True);capture('custom-item-added')
 press('Custom item','custom-item-expand',partial=True,up=False)
 press('arrow-up','custom-item-reorder',scroll=True);capture('custom-item-reordered')
 press('arrow-down','custom-item-reorder-back',scroll=True);capture('custom-item-order-restored')
 press('trash','custom-item-delete',scroll=True)
 t=capture('custom-item-delete-dialog')
 if present(t,'OK'):press('OK','custom-item-delete-confirm',scroll=False)
 capture('custom-item-delete-result')
 press('Save as template','save-template-open')
 t=capture('template-name-prompt')
 field=next((n for n in nodes(t) if 'EditText' in n.get('class','')),None)
 if field is None:raise RuntimeError('Template name field unavailable')
 click(field);type_text('QA%sTemplate');key('4');time.sleep(.4)
 press('Save','template-save-confirm',scroll=False);capture('template-saved')
def designs():
 editor()
 go('Preview & print','design-preview','Print / PDF')
 press('Program design','design-open')
 for name in ['Original leaves','Classic single','Classic double','Corner diamonds','Olive branch','Ornamental','Minimal','Original symbol','Open book','Olive sprig','Morning light','Lily','North star','No symbol']:
  press(name,'design-'+name.lower().replace(' ','-'));capture('design-'+name.lower().replace(' ','-')+'-selected')
 # Restore visual defaults for remaining QA interactions.
 top('design-restore-top')
 press('Original leaves','design-restore-frame')
 press('Original symbol','design-restore-mark')
 top('preview-return-top')
 for name in ['Script','Agenda','Handout']:press(name,'preview-' + name.lower());capture('preview-' + name.lower()+'-selected')
def settings():
 home();press('Settings','settings-open',scroll=False)
 capture('settings-start')
 edit_text('Ward / Branch','QA Default Ward')
 press('LanguageEnglishTagalogCebuano','settings-ui-language',partial=True)
 press('Tagalog','settings-tagalog',scroll=False);capture('settings-tagalog-active')
 # Use the header's accessible current-language button, not guessed coordinates.
 press('Tagalog','settings-lang-reopen',partial=True,scroll=False)
 press('English','settings-english',scroll=False);capture('settings-english-active')
 press('Download backup','settings-backup');capture('backup-file-provider')
 key('4');time.sleep(.5)
 press('Restore backup','settings-restore',partial=True);capture('restore-file-provider')
 key('4');assert_alive()
def backup_restore():
 home();press('Settings','backup-settings',scroll=False)
 shell('mkdir','-p','/sdcard/Documents/WardPlannerBackupQA')
 press('Download backup','backup-download')
 t=capture('backup-system-folder-picker')
 if present(t,'Documents'):press('Documents','backup-documents',scroll=False)
 else:
  press_one(['Show roots','Open from','Navigation menu'],'backup-picker-roots',partial=True)
  press('Documents','backup-documents',scroll=False)
 press('WardPlannerBackupQA','backup-qa-folder',scroll=False)
 press_one(['USE THIS FOLDER','Use this folder'],'backup-use-folder')
 t=capture('backup-folder-consent')
 el=match(t,'Allow')
 if el is not None:click(el);time.sleep(1.5)
 capture('backup-save-return')
 files=shell("find /sdcard/Documents/WardPlannerBackupQA -type f -iname '*.json' 2>/dev/null || true").splitlines()
 assert files,'No backup JSON created'
 raw=path/'synthetic-backup.json';adb('pull',files[0],str(raw))
 data=json.loads(raw.read_text());assert data.get('id')==1 and isinstance(data.get('list'),list) and isinstance(data.get('templates'),list)
 # Restore from the same synthetic file only; never a real user record.
 press('Restore backup','restore-choose',partial=True)
 t=capture('restore-system-file-picker')
 if not present(t,'ward-backup.json',True):
  if present(t,'Documents',False) and not present(t,'WardPlannerBackupQA',True):
   press('Documents','restore-documents',scroll=False)
  elif not present(t,'WardPlannerBackupQA',True):
   press_one(['Show roots','Open from','Navigation menu'],'restore-picker-roots',partial=True)
   press('Documents','restore-documents',scroll=False)
 t=capture('restore-folder-list')
 if present(t,'WardPlannerBackupQA'):press('WardPlannerBackupQA','restore-folder',scroll=False)
 press('ward-backup.json','restore-select-file',partial=False,scroll=False)
 t=capture('restore-confirmation');assert present(t,'Replace all programs?',True)
 press('Cancel','restore-cancel',scroll=False);capture('restore-cancelled')
def no_external_share():
 editor();go('Share','share-controls','Close')
 press('Conductor’s script','share-conductor');capture('share-conductor-active')
 press('Handout','share-handout');capture('share-handout-active')
 press('Copy text','share-copy-text');capture('copy-text-confirm')
 press('QR code','share-qr-code');capture('qr-visible')
 # Online share-links intentionally not sent to any third party; test offline
 # generated fallback and chooser cancellation on synthetic emulator only.
 shell('cmd','connectivity','airplane-mode','enable')
 try:
  press('Copy link','share-copy-link');time.sleep(14);capture('share-offline-copy-link')
  press('Share link','share-link');time.sleep(14);capture('share-link-system-chooser')
  key('4');time.sleep(.7)
 finally:shell('cmd','connectivity','airplane-mode','disable')
 capture('share-closed-no-send')
from PIL import Image, ImageOps, ImageChops
import io,base64,json
templates={"minus":"iVBORw0KGgoAAAANSUhEUgAAACwAAAAfCAIAAAATCLhVAAACbElEQVR4nGP8/vMXw0ADpoF2AAPDqCMQYNQRMMBCjKLV2w48fv4KwrYx0TPT16C3I75+/9E0aeHnr98g3PuPn1PdEYSj4+zlm3AXMDAwbD948v3Hz/R2xL5j5yCM1AgfBgaGP3/+nrhwja6O+PHz16a9xxgYGHTVlfxdbSCCe46coasjzl299e7DJwYGBjszfXVFWUF+XgYGhm0HTiJHEM0dsf/4eQjDWFeNlZXF2cqYgYHh+4+fJ85TM0bwOeLX79+b9x6DsA21VBkYGGxNdSFceEKhCsCXRS9cu/Pi9TsGBgZnKyNIRBjrqkOkNu09VpMTy83FCVf8/NVbYuzj5+Ph4mAnwREHTl6AMOzM9CEMGQlRQ23V81dvf/32/fSlmw4WBnDFTtGF33/8JOiIBd2VyLogAGd0/Pn7d9PuoxC2uYEWXNzV2gTC2HecajGCMyQuXb/75MVrBgYGbi5OWSmxH7C2j66GEoSxee+xysxoTljYzmorYfhP2D51ZVkSHHEQFhdfv33XdovHVPD+4+czl2/amupBuHAGGQB7dPz9928TLF/gAQdOXCDbYmSAPSSu3Lx///FzCNvH2UpUkB9Zdv6a7RDGxj1HytIj2dlYaeKIw6cvQhge9mZTGvLRZNMifS2DsxgYGN68+3j+6m0LQy10/SQCLNHx//9/eBllb26AqUBSTNhUD1qbw5MOlR1x/c7Dm/ceQ9jm+ppYtTlbG0MYG/cc/f37D/Udcej0JQhDXUlWUVYSqza44569fHPxxl3qO2LrvuMQhputKSMjI1Zt2moKQgJ8EDbleYRxtAcGBaOOgIFB4QgAWoTXlkgFYxgAAAAASUVORK5CYII=","plus":"iVBORw0KGgoAAAANSUhEUgAAACsAAAAfCAIAAADx1KMsAAACtklEQVR4nGP8/vMXw4ACpoG1ftQFoy6AAhZiFK3eduDx81cQto2Jnpm+Bl1d8PX7j6ZJCz9//Qbh3n/8nLouIBwLZy/fhFvPwMCw/eDJ9x8/09UF+46dgzBSI3wYGBj+/Pl74sI1grqWb94bV9wWV9xGqQt+/Py1ae8xBgYGXXUlf1cbiOCeI2cImvvq7ftDpy4eOnWRUhecu3rr3YdPDAwMdmb66oqygvy8DAwM2w6cRI4XCgEBF+w/fh7CMNZVY2VlcbYyZmBg+P7j54nzhCOCCi749fv35r3HIGxDLVUGBgZbU10IF544KAf4cuOFa3devH7HwMDgbGUECX9jXXWI1Ka9x2pyYrm5OOGKn796i6z3y9fvWMX5+Xi4ONiJdcGBkxcgDDszfQhDRkLUUFv1/NXbX799P33ppoOFAVyxU3Th9x8/MQ2xDM5C5i7orkTWxYAnFv78/btp91EI29xACy7uam0CYew7Tp2IwBkGl67fffLiNQMDAzcXp6yU2A9YQ0ZXQwnC2Lz3WGVmNCcsSGe1lTD8R2jfsPvw2h2HGBgYFvdWIxurrixLrAsOwqLg67fv2m7xmAref/x85vJNW1M9CBfOgIBz125Bxc300HWiAuyx8Pffv02wXIAHHDhxgaAaggB7GFy5ef/+4+cQto+zlaggP7Ls/DXbIYyNe46UpUeys7FS3wWHT0NLUw97sykN+WiyaZG+kBT+5t3H81dvWxhqoesnBWCJhf///8MLIntzA0wFkmLCpnrQChqeXKjpgut3Ht689xjCNtfXxKrN2doYwti45+jv338wFeTEBd3et/T2vqXkuODQ6UsQhrqSrKKsJFZtcJc9e/nm4o27mAqYmZhYWVlYWQm3gLC4YOu+4xCGm60pIyMjVm3aagpCAnwQNoU5gnG0zzTqgkHhAgAsh/lJcoAosAAAAABJRU5ErkJggg==","moon":"iVBORw0KGgoAAAANSUhEUgAAACgAAAAoCAIAAAADnC86AAAEZ0lEQVR4nGP8/vMXw0AApgGxddRiegIW4pX++/fv7OVbR85evnzj3o27Dz98+uLrYtVZnkGexYzEpOr3Hz9PWrhuzfYDn798Q5Oa11XuZGlEhsWEfTxn5Za+uau/ff+BVfbhs5dk2ErY4ubJi+au2grniggKmOqrK0hLTl+6ASLiYmVCfYuremYv27gHwuZgZ6vJiYsJcGVgYFi74xBE0MJAS1ZSlMoWz1y2CW6rlqrCjJZiOSkxCHfFlr0QRoSvM3m24rR4z9Gz7dOXQtjRAa6NBYkszMxw2dv3n0AdpKZAtsVY8vG37z8Km6dA2Npqimi2MjAw8HJzQRj///+npsUzl2/+/PUbAwMDOxvr9OYiNFsZGBh4eaAWM5BvL4bFf//+W7x+F4RdmxsPj1dkIMjHC2E8IjcvYbH45MVr7z58YmBg4OfjgaRhTODlYA5hzF+9nWoWb91/AsIw09fApSfEy4Gfj4eBgeHYuSu3HzyljsXnrtyCMCwNtXHpYWdjjfJ1gbBTKjofPHlBBYtfvfkAYVgZ6eDRlhDiwczMxMDA8PDpS+/k8j1Hz2JVdv7q7dkrNh84eQFTCr2SUHeO+fnrNwMDw50DyzDTMzLYuv9EXuPEv3//QbgmehoZUX7qSrJiwoKv3r6/cffRzOWbz1y6AZFNDvOuzY3DZ7GeV9Knz18ZGBiu7lzIzcWBx2IGBoYT56+lVHZ9+fodvzIGBgZRIcHTG2cgi6AHNQcbK4Tx8xfh6tLCUGvttGZT3MkQDri52NFE0C2Wk5aAMO4+fEbQOAYGBnUl2dVTGrfM6fB1thIXEYSLi4sI+rla5yWEQLgKMGPhAL2sNtJWhUTMgVMXifEKBOioK05uyGdgYPj05du9h0+V5KX5eLgYGBg6pi+DKFCUk0LTgu5jYx01CGP11n1//v4l0mI44OPhMtBW5YOVqRt2H4YwrI3R8wi6xXbmBny83AwMDK/efli7/RCpFiODTXuOvXj9joGBQZCf18nSkIDFnOxs8UEeEHb3rBUfP30hz9afv343T14EYefGBzExoVuEpXZKDPGA5OA37z8UwOpHUkH9hPmv371nYGBQkpWMC3LHVIDFYiEBvqbCJAh7/4nzNb1zSLW1a+byFZuhrZTm4mSsBRH2Bn2Uv0s8zJlLNuyu75/3+88fYqx88fpdamX3tCUbINzUCF9rY12sKnG2q//9+1fRNXPV1gMQrpSYcE5cUICbDRcn9uLs379/81Zv65m98gfMQG9HiymNBYyMjKRZDAGdM5bDW7IMDAzsbKyuNiY2pnp6GsoaSrIfP389e/XW+at3Lly9feH67a/fEG1vHyfL3upsdlg5SLLFDAwMB09dqO6e/eTFG/zK4ICZmak6KyYpzBu/MqK6MD9//Z69YvOyjXuevXqLX6W3o0VpWqSCDHoBSabFcHDywrU9R8/dvPfo1v3HL16/Y2djFRHkFxcVUpKV1FJTtDbWUVeUJdIo0iymIhh5HfORZzEArK6Pq2btSVEAAAAASUVORK5CYII=","fullscreen":"iVBORw0KGgoAAAANSUhEUgAAACgAAAAoCAIAAAADnC86AAACEUlEQVR4nGP8/vMXw0AApgGxddRiegIWNP6Pn7+6Zq3Yc+T0kxdv/v37Bxc30FKZ3lIsKSqE1ZTnr99l1vReuHYHLsLExCQrKepma1aaFsHGim4LA5qP//z9G5hRM2/V1kfPXiHbysDAcOHand2HT+Ny/u7Dp5FtZWBg+Pfv38OnL2ev2BycVfvn718CFk9euO76nYdYjRYXETQ30MJlsZm+pqiQIFapyzfuzVy6EVOcETkfu8eX3Lz3mIGBITHUqyg5lJebC5dNBMHnr9/65q6ev3obAwODjrriljkdaApQfHz34TMIoyQlnBJbGRgYeLm5SlLCIexb9x5jKkCPYwiDm4uDElvRDPn1+w8Bi+kJRrjFijIScJIqAI+BKNnp0o27Jy9cszDQ1tVQoorFeAxkHK2PRy0etXh4Wfz2/ccVm/e+ff+RWqbjMRClAPFMLLt+56Gmivz2+V1UsRiPgSg+hrR7cLV+yAB4DBwccTzyLGZhZoYwqFJlwQ1hZSHUoFdVlIEw1m0/iLWFRjz4+ev3mm0HIGx1ZVlMBShu8bQ3g6TA6t451b1zkKVI7cIgAy8HC0xBFB9nxQZqqSpg1Xzh2p09R85glWJgYNhz5AwuW3U1lNIifQlYzMLMvG56c0q4j5yUGBMTipS4iKCZviYui031NNC6MExMTPLS4qkRvqunNMKTDjIYbfqMWkwzAADes9tRbQEvMwAAAABJRU5ErkJggg=="}
locations={'minus':(58,448),'plus':(170,448),'moon':(284,444),'fullscreen':(397,444)}
def binary(im,dark=False):
 g=im.convert('L')
 return g.point(lambda p:255 if (p>180 if dark else p<180) else 0)
def count(im):return im.histogram()[255]
def match_template(img,name,anchor=(80,463),dark=False):
 ref=binary(Image.open(io.BytesIO(base64.b64decode(templates[name]))))
 w,h=ref.size; x0,y0=locations[name]; x0+=round(anchor[0]-80);y0+=round(anchor[1]-463)
 n=count(ref);best=(0,None)
 for x in range(x0-13,x0+14):
  for y in range(y0-13,y0+14):
   if x<0 or y<0 or x+w>img.width or y+h>img.height:continue
   crop=binary(img.crop((x,y,x+w,y+h)),dark)
   hit=count(ImageChops.multiply(ref,crop))
   union=n+count(crop)-hit
   score=hit/union if union else 0
   if score>best[0]:best=(score,(x,y,x+w,y+h))
 return best

def conduct_glyph(name,night=False):
 # New screenshot plus OCR anchor, then match the real template glyph.
 t=ocr_tree('appearance-'+name+'-'+str(sequence)+'-'+str(time.time_ns()))
 minus=match(t,'A−')
 if minus is None:minus=match(t,'A-')
 if minus is None:raise RuntimeError('Cannot observe actual A− anchor for '+name)
 bounds=rect(minus);anchor=((bounds[0]+bounds[2])/2,(bounds[1]+bounds[3])/2)
 f=path/(next(reversed(capture_source))+'.png')
 image=Image.open(f).convert('RGB')
 score,b=match_template(image,name,anchor,dark=night)
 assert b is not None and score>=.70,('Glyph template could not identify actual '+name,score,b)
 results.append({'state':'conduct-appearance-observed-'+name,'score':score,'bounds':b,'source':f.name})
 shell('input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));time.sleep(.6)
def appearance_sample(name):
 t=ocr_tree('appearance-'+name+'-'+str(time.time_ns()))
 file=path/(next(reversed(capture_source))+'.png')
 image=Image.open(file).convert('L')
 word=match(t,'Good')
 width,height=image.size
 # Median of a broad middle area measures actual mode background.
 median=ImageOps.autocontrast(image).crop((0,int(height*.35),width,int(height*.7))).histogram()
 # use original pixel luminance, not normalized values
 counts=image.crop((0,int(height*.35),width,int(height*.7))).histogram()
 total=sum(counts);cum=0;value=0
 for i,n in enumerate(counts):
  cum+=n
  if cum>=total/2:value=i;break
 size=rect(word)[3]-rect(word)[1] if word is not None else None
 edit=match(t,'Edit')
 status_strip=Image.open(file).convert('RGB').crop((0,0,width,64))
 status_ink=sum(1 for p in status_strip.getdata() if max(p)<110)
 results.append({'state':'conduct-appearance-'+name,'file':file.name,'wordHeight':size,'median':value,'editBounds':rect(edit) if edit is not None else None,'statusInk':status_ink})
 return size,value,rect(edit) if edit is not None else None,status_ink
def conduct_appearance():
 editor();press('Conduct','appearance-conduct',scroll=False);time.sleep(1)
 base=appearance_sample('before')
 conduct_glyph('plus');larger=appearance_sample('larger')
 assert base[0] is not None and larger[0] is not None and larger[0]>base[0],('Observed script text did not increase',base,larger)
 conduct_glyph('minus');smaller=appearance_sample('smaller')
 assert smaller[0] is not None and smaller[0]<larger[0],('Observed script text did not decrease',smaller,larger)
 conduct_glyph('moon');dark=appearance_sample('night')
 assert dark[1]<smaller[1]-50,('Night mode background did not darken',smaller,dark)
 conduct_glyph('moon',night=True);light=appearance_sample('light')
 assert light[1]>dark[1]+50,('Night mode did not restore',dark,light)

 conduct_glyph('fullscreen')
 # Android's first-use immersive tutorial is proof the request reached the OS.
 # Dismiss only its actual visible Got it button before comparing full-screen
 # bounds and checking the reverse transition.
 t=capture('appearance-fullscreen-system')
 if present(t,'Viewing full screen',True):
  got=match(t,'Got it')
  assert got is not None,'Fullscreen tutorial requires acknowledgement'
  click(got);time.sleep(1.2)
 full=appearance_sample('fullscreen')
 assert light[3]>100 and full[3]<light[3]*.15,('Actual Android status icons did not disappear after fullscreen',light,full)
 conduct_glyph('fullscreen');time.sleep(1.2)
 exitfull=appearance_sample('exit-fullscreen')
 assert exitfull[3]>light[3]*.5,('Actual Android status icons did not return after fullscreen exit',light,exitfull)

def delete_record():
 editor();edit_text('Title','QA Delete Record',True);top('delete-editor-top')
 press('Back','delete-back',scroll=False);press('Programs','delete-programs',scroll=False)
 def locate_target():
  for i in range(10):
   t=capture('delete-target-'+str(i))
   title=match(t,'QA Delete Record · Draft')
   if title is None:title=match(t,'QA Delete Record')
   if title is not None:
    parents={child:parent for parent in t.iter() for child in parent}
    ancestor=title
    while ancestor in parents:
     ancestor=parents[ancestor]
     menu=match(ancestor,'Menu')
     if menu is not None:return ancestor,menu
   swipe_observed(t,True)
  raise RuntimeError('Synthetic target and its own Menu not observed')
 def open_delete():
  card,menu=locate_target()
  # Restore/Cancel can leave the selected card's menu open. Never blindly toggle.
  if match(card,'Delete') is None:
   click(menu);time.sleep(.6)
  t=capture('delete-target-menu')
  if match(t,'Delete') is None:
   for i in range(6):
    swipe_observed(t,True);t=capture('delete-target-menu-scroll-'+str(i))
    if match(t,'Delete') is not None:break
  delete=match(t,'Delete')
  assert delete is not None,'Delete action not actually exposed'
  click(delete);time.sleep(.7)
  t=capture('delete-synthetic-confirmation')
  assert present(t,'Delete?',True) and present(t,'Cancel') and present(t,'OK'),'Delete confirmation missing'
  return t
 t=open_delete();click(match(t,'Cancel'));time.sleep(.6)
 top('delete-cancel-return-top')
 card,menu=locate_target()
 assert present(card,'QA Delete Record',True),'Cancel incorrectly removed synthetic record'
 capture('delete-cancel-preserved')
 top('delete-confirm-return-top')
 t=open_delete();click(match(t,'OK'));time.sleep(.9)
 home();press('Programs','delete-confirm-reload',scroll=False)
 for i in range(6):
  t=capture('delete-confirm-verify-'+str(i))
  assert not present(t,'QA Delete Record',True),'Confirmed synthetic deletion not persisted'
  if present(t,'Stored on this device',True):break
  swipe_observed(t,True)
 else:raise RuntimeError('Did not observe end of synthetic program list')
 capture('delete-confirmed-synthetic-record-removed')

def conduct_controls():
 editor()
 press('Conduct','editor-to-conduct',scroll=False)
 t=capture('conduct-opened')
 if not present(t,'Teleprompter',True):
  t=capture('editor-retry-conduct');el=match(t,'Conduct')
  if el is not None:click(el);time.sleep(1.0)
  t=capture('conduct-retry')
  assert present(t,'Teleprompter',True),'Conduct route failed'
 press('Reset','conduct-reset',scroll=False);capture('conduct-reset-active')
 press('Agenda','conduct-agenda',scroll=False);capture('conduct-agenda-open')
 press('Script','conduct-script',scroll=False);capture('conduct-script-open')
 press('Teleprompter','conduct-open',scroll=True);capture('teleprompter-open')
 press('Scroll','teleprompter-start',scroll=True);time.sleep(2);capture('teleprompter-movement')
 press('Pause','teleprompter-stop',scroll=False);capture('teleprompter-stop-confirm')
 press('Sections','teleprompter-back',scroll=True);capture('conduct-sections')
 key('4');time.sleep(.5);capture('editor-return-after-conduct')
try:
 apk=pathlib.Path('out/Ward-Planner-React-Native.apk')
 expected=os.environ['AUDIT_APK_SHA256']
 assert hashlib.sha256(apk.read_bytes()).hexdigest()==expected
 print('Verified exact repaired candidate APK SHA256',expected,flush=True)
 adb('install',str(apk))
 shell('wm','size','780x1688');shell('wm','density','320')
 shell('settings','put','system','font_scale','1.0')
 shell('settings','put','system','screen_off_timeout','2147483647')
 time.sleep(5)
 shell('logcat','-c')
 mode=os.environ.get('FUNCTION')
 if mode=='delete':
  group('synthetic-record-delete-cancel-and-confirm',delete_record)
 else:
  group('conduct-appearance-font-night-fullscreen',conduct_appearance)
finally:
 (path/'audit.json').write_text(json.dumps(results,indent=2))
 (path/'run.log').write_bytes(adb('logcat','-d'))
 blocked=[x for x in results if x.get('status')=='blocked'];print('BLOCKED GROUPS',blocked,flush=True)
 if blocked:raise RuntimeError('One or more required Android functional tests unverified')
