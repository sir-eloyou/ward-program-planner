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
  if scroll:swipe(up if i<10 else not up)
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
   if name=='share-pdf-save' and '/WardPlannerQA/' not in item:continue
   dest=path/(name+'-'+pathlib.Path(item).name)
   adb('pull',item,str(dest))
   assert dest.read_bytes()[:5]==b'%PDF-','Invalid PDF header'
   pdftext=sp.check_output(['pdftotext',str(dest),'-'],stderr=sp.STDOUT).decode().strip()
   assert 'Sacrament Meeting' in pdftext, 'PDF content missing program title'
   assert 'Attendance: 10' in pdftext,'PDF content missing recorded attendance'
   (dest.with_suffix('.txt')).write_text(pdftext)
   images=sp.check_output(['pdfimages','-list',str(dest)],stderr=sp.STDOUT).decode()
   (dest.with_suffix('.images.txt')).write_text(images)
   assert any(re.match(r'^\s*\d+\s+\d+\s+image\s+',line) for line in images.splitlines()), 'PDF has no embedded logo image'
   sp.check_call(['pdftoppm','-png','-f','1','-l','1','-singlefile','-r','120',str(dest),str(dest.with_suffix(''))],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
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

def set_tagalog_hymn(prefix,expect_pin):
 top(prefix+'-editor-top')
 press('Opening hymn',prefix+'-opening-hymn',partial=True)
 press('Tagalog',prefix+'-tagalog-tab',scroll=True)
 press('Search hymns by number or title',prefix+'-hymn-field',partial=True)
 type_text('katotohanan');time.sleep(.9);key('4')
 capture(prefix+'-tagalog-results')
 press('Katotohanan ng Diyos',prefix+'-tagalog-result',partial=True)
 t=capture(prefix+'-selected')
 if present(t,'Replace hymn details in all languages?',True):press('OK',prefix+'-replace-confirm',scroll=False)
 if expect_pin:
  t=capture(prefix+'-explicit-hymn')
  # Actual catalogue selection must save the resolved output edition.
  if not present(t,'Selected output edition: Tagalog',True):
   press('Use Tagalog',prefix+'-explicit-tagalog',scroll=True)
   t=capture(prefix+'-selected-edition')
   assert present(t,'Selected output edition: Tagalog',True),'Explicit edition indicator unavailable'
 top(prefix+'-return-top')
 go('Preview & print',prefix+'-preview','Print / PDF')
 if expect_pin:
  # Program output remains English throughout, while selected hymn title and
  # number are Tagalog. Scroll until the actual rendered wording is visible.
  for mode,desired in [('Script','Katotohanan ng Diyos'),('Agenda','Katotohanan ng Diyos'),('Handout','Katotohanan ng Diyos')]:
   top(prefix+'-'+mode+'-top');press(mode,prefix+'-'+mode+'-tab',scroll=True)
   for i in range(8):
    t=capture(prefix+'-'+mode+'-output-'+str(i))
    if present(t,desired,True):
     assert present(t,'11',True),str(labels(t))
     assert not present(t,'Truth Eternal',True),'Localized hymn reverted to English'
     break
    swipe(True)
   else:raise RuntimeError('Selected Tagalog title not visible in '+mode)
 else:
  for i in range(8):
   t=capture(prefix+'-english-output-'+str(i))
   if present(t,'Truth Eternal',True):
    assert present(t,'4',True)
    break
   swipe(True)
  else:raise RuntimeError('Could not reproduce original English-title substitution')
def mixed_language():
 attendance()
 edit_text('Title','QA Mixed Language')
 set_tagalog_hymn('before',False)
 shell('am','force-stop',PKG)
 assert os.environ.get('SIGNER_MATCH')=='1','Signer mismatch: do not uninstall previous app'
 print(adb('install','-r','out/Ward-Planner-React-Native.apk').decode(),flush=True)
 home();press('Programs','mixed-after-programs',scroll=False)
 # The synthetic named record should be first among upcoming programs.
 t=capture('mixed-after-list')
 if not present(t,'QA Mixed Language',True):raise RuntimeError('Original mixed-language record missing after upgrade')
 press('Edit','mixed-after-edit',scroll=True)
 t=capture('mixed-after-original-record')
 assert present(t,'QA Mixed Language',True),'Wrong synthetic record opened'
 set_tagalog_hymn('after',True)
 top('mixed-pdf-preview-top')
 press('Print / PDF','mixed-pdf-print');time.sleep(3);capture('mixed-pdf-native-dialog')
 t=capture('mixed-pdf-destination')
 if not present(t,'Save as PDF',True):
  press_one(['Select a printer','Printer','All printers'],'mixed-pdf-destination-menu',partial=True)
  press('Save as PDF','mixed-pdf-destination-save',partial=True,scroll=False)
 press_one(['Save to PDF','Save PDF'],'mixed-pdf-save-button')
 time.sleep(2);capture('mixed-pdf-file-picker');press_one(['Save','SAVE'],'mixed-pdf-save-file')
 time.sleep(2);capture('mixed-pdf-return')
 files=shell("find /sdcard/Download /sdcard/Documents -type f -iname '*.pdf' 2>/dev/null || true").splitlines()
 assert files,'Mixed-language PDF missing'
 dest=path/'mixed-language.pdf';adb('pull',files[0],str(dest))
 assert dest.read_bytes()[:5]==b'%PDF-'
 content=sp.check_output(['pdftotext',str(dest),'-']).decode()
 assert 'QA Mixed Language' in content and 'Katotohanan ng Diyos' in content and '#11' in content and 'Truth Eternal' not in content and 'Attendance: 10' in content,content
 (path/'mixed-language-pdf.txt').write_text(content)
 images=sp.check_output(['pdfimages','-list',str(dest)]).decode()
 assert any(re.match(r'^\s*\d+\s+\d+\s+image\s+',line) for line in images.splitlines()),'Missing original PDF logo'
 (path/'mixed-language-pdf-images.txt').write_text(images)
 sp.check_call(['pdftoppm','-png','-f','1','-l','1','-singlefile','-r','120',str(dest),str(path/'mixed-language')])
 assert_alive()
 # Copy only locally to clipboard, do not upload or send any program record.
 key('4');capture('mixed-after-return-editor')
 press('Share','mixed-share');capture('mixed-share-panel')
 press('Copy text','mixed-copy-handout');capture('mixed-copy-confirm')
 key('4');assert_alive()
def hymn():
 editor()
 top('hymn-editor-top')
 press('Opening hymn','hymn-item',partial=True)
 capture('hymn-item-open')
 press('Search hymns by number or title','hymn-search-field',partial=True)
 time.sleep(.5);show_raw('hymn-keyboard')
 capture('hymn-focused-visible')
 # Broad query, rapid query mutation and zero-match query. All inputs are
 # synthetic, no program/member data is transmitted.
 for i,value in enumerate(['a','m','a','z','i','n','g']):
  begin=time.monotonic()
  type_text(value)
  show_raw(f'hymn-rapid-{i}')
  assert_alive()
  print('INPUT_AND_CAPTURE_MS',value,int((time.monotonic()-begin)*1000),flush=True)
 time.sleep(1)
 capture('hymn-query-settled')
 # Clear typed text, verify query input handling and select an exact index.
 key('KEYCODE_MOVE_END',*(['KEYCODE_DEL']*7))
 show_raw('hymn-cleared')
 type_text('1')
 time.sleep(1)
 show_raw('hymn-number-results')
 key('4') # dismiss keyboard, not the app
 assert_alive()
 # Use visible title within actual result button.
 press('The Morning Breaks','hymn-select',partial=True)
 capture('hymn-selected')
 assert_alive()
 # Broad query repeated with pagination, all results remain accessible.
 press('Search hymns by number or title','hymn-broad-field',partial=True)
 type_text('a');time.sleep(1);key('4');capture('hymn-broad-results')
 press('Next page','hymn-next-page',scroll=True);capture('hymn-page-two')
 press('Previous page','hymn-prev-page',scroll=True,up=False);capture('hymn-page-one')
 swipe(False);swipe(False)
 # Reopen input and search for no-result string; confirm manual fallback.
 press('Search hymns by number or title','hymn-search-again',partial=True,up=False)
 key('KEYCODE_MOVE_END','KEYCODE_DEL');type_text('zzzz99999');time.sleep(1);show_raw('hymn-no-match')
 key('4');t=capture('hymn-no-match-result')
 if not present(t,'No match. Enter manually below.',True):
  for i in range(3):
   swipe(True);t=capture('hymn-no-match-visible-'+str(i))
   if present(t,'No match. Enter manually below.',True):break
 assert present(t,'No match. Enter manually below.',True),'No-match guidance not verified'
 back('hymn-return');assert_alive()
 crash=shell('logcat -d -b crash || true')
 assert 'Process: '+PKG not in crash,'App crash recorded during search'
 (path/'hymn-crash-buffer.txt').write_text(crash)
def print_direct():
 attendance()
 go('Preview & print','pdf-preview','Print / PDF')
 press('Print / PDF','pdf-print');time.sleep(3)
 show_raw('pdf-native-dialog')
 t=capture('pdf-native-dialog-tree')
 if error_dialog(t):raise RuntimeError('App error dialog: '+str(labels(t)))
 # AOSP destination must be Save as PDF; never send anything to a printer.
 if not present(t,'Save as PDF',True):
  press_one(['Select a printer','Printer','All printers'],'pdf-destination',partial=True)
  press('Save as PDF','pdf-select-save',partial=True,scroll=False)
 t=capture('pdf-save-destination')
 assert present(t,'Save as PDF',True),'Destination is not Save as PDF'
 press_one(['Save to PDF','Save PDF'],'pdf-save-button',partial=False)
 time.sleep(2);show_raw('pdf-system-file-dialog')
 press_one(['Save','SAVE'],'pdf-file-save',partial=False)
 time.sleep(2);capture('pdf-save-return')
 capture_pdf('direct-print');assert_alive()
def share_pdf():
 attendance()
 go('Share','share-pdf','Close')
 press('Share PDF','share-pdf-button',partial=False)
 time.sleep(3);show_raw('share-pdf-system-chooser')
 t=capture('share-pdf-system-tree')
 if error_dialog(t):raise RuntimeError('Share PDF app error: '+str(labels(t)))
 # Require evidence of Android chooser; cancel without communicating to others.
 top_window=shell('dumpsys window windows | grep -E "mCurrentFocus|mFocusedApp" || true')
 print('SHARE chooser window',top_window,flush=True)
 assert any(word in top_window.lower() for word in ['chooser','resolver','sharesheet']) or any('share' in x.lower() for x in labels(t)) and not present(t,'Copy link'), 'Native sharing target chooser not confirmed'
 key('4');time.sleep(1);assert_alive();capture('share-pdf-return')
 shell('mkdir','-p','/sdcard/Documents/WardPlannerQA')
 press('PDF','save-pdf-button',partial=False)
 time.sleep(2);show_raw('save-pdf-system-picker')
 t=capture('save-pdf-system-picker-tree')
 if error_dialog(t):raise RuntimeError('Save PDF app error: '+str(labels(t)))
 if present(t,'Documents',False):press('Documents','save-documents',scroll=False)
 else:
  press_one(['Show roots','Open from','Navigation menu'],'save-picker-roots',partial=True)
  press('Documents','save-documents',scroll=False)
 press('WardPlannerQA','save-qa-folder',scroll=False)
 press_one(['USE THIS FOLDER','Use this folder'],'save-use-folder',partial=False)
 t=capture('save-folder-consent')
 allow=match(t,'Allow')
 if allow is not None:click(allow);time.sleep(2)
 capture('save-pdf-return');capture_pdf('share-pdf-save');assert_alive()
try:
 apk=pathlib.Path('out/Ward-Planner-React-Native.apk')
 expected=os.environ['AUDIT_APK_SHA256']
 assert hashlib.sha256(apk.read_bytes()).hexdigest()==expected
 print('Verified exact repaired candidate APK SHA256',expected,flush=True)
 if os.environ.get('FUNCTION')=='mixed':
  old=pathlib.Path('old/Ward-Planner-React-Native.apk')
  assert hashlib.sha256(old.read_bytes()).hexdigest()=='40fa6861d0bd95026a088245e3ae5cf414fbd4e45acac50d22d69074686258dc'
  adb('install',str(old))
 else:adb('install',str(apk))
 shell('wm','size','780x1688');shell('wm','density','320')
 shell('settings','put','system','font_scale','1.0')
 shell('settings','put','system','screen_off_timeout','2147483647')
 time.sleep(5)
 shell('logcat','-c')
 if os.environ.get('FUNCTION')=='mixed':
  group('mixed-language-original-and-updated-pdf',mixed_language)
 elif os.environ.get('FUNCTION')=='hymn':
  group('hymn-search',hymn)
 else:
  group('native-print',print_direct)
  group('share-save-pdf',share_pdf)
finally:
 (path/'audit.json').write_text(json.dumps(results,indent=2))
 (path/'run.log').write_bytes(adb('logcat','-d'))
 blocked=[x for x in results if x.get('status')=='blocked'];print('BLOCKED GROUPS',blocked,flush=True)
 if blocked:raise RuntimeError('One or more required Android functional tests unverified')
