"""Exercise a release APK on a clean synthetic Android emulator.
Recover only from the emulator's Quickstep/launcher ANR, never app failures.
"""
import subprocess as sp, time, pathlib, xml.etree.ElementTree as ET, re, csv, io
path=pathlib.Path("screens")
path.mkdir(exist_ok=True)
PKG='com.angelocaringal.wardplanner.nativepreview'
ACTIVITY=PKG+'/.MainActivity'
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT,timeout=40)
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
  if any(match(t,label,True) is not None for label in ('Ward Program Planner','Quick start','Sacrament Meeting')):return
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
 # Capture the editor's actual scroll positions while searching directly for
 # the first agenda heading; do not scroll to the bottom then reverse.
 for i in range(14):
  t=capture('editor-scroll-'+str(i+1))
  if match(t,'Program order',True) is not None:break
  swipe_observed(t,True)
 else:raise RuntimeError('Program order heading unreachable')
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
  press('Conductor’s script','share-script',partial=False,scroll=True);capture('share-script-open')
def conduct():
 editor()
 press('Conduct','editor-to-conduct',scroll=False)
 t=capture('conduct-opened')
 if match(t,'Teleprompter',True) is None:
  # If route did not settle, retry the observed editor action exactly once.
  stable=capture('editor-conduct-retry')
  visible=match(stable,'Conduct')
  if visible is not None: click(visible);time.sleep(1.2)
  t=capture('conduct-retry-opened')
  if match(t,'Teleprompter',True) is None and (match(t,'Edit',True) is not None or match(t,'Reset',True) is not None):
   for scan in range(4):
    swipe(True);t=capture('conduct-scroll-to-teleprompter-'+str(scan))
    if match(t,'Teleprompter',True) is not None:break
  if match(t,'Teleprompter',True) is None: raise RuntimeError('Conduct did not reach Teleprompter control')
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
try:
 apk=pathlib.Path('out/Ward-Planner-React-Native.apk')
 expected=os.environ['AUDIT_APK_SHA256']
 assert hashlib.sha256(apk.read_bytes()).hexdigest()==expected
 print('Verified exact repaired candidate APK SHA256',expected,flush=True)
 adb('install',str(apk))
 shell('wm','size',f'{W*2}x{H*2}')
 shell('wm','density','320')
 shell('settings','put','system','font_scale',SCALE)
 shell('settings','put','system','screen_off_timeout','2147483647')
 time.sleep(6)
 print('AFTER candidate profile',W,H,SCALE,flush=True)
 group('navigation',navigation)
 group('agenda',agenda)
 group('preview',preview)
 group('share',share)
 group('conduct',conduct)
 if detail:
  for label in TYPES:group('template-'+label,lambda label=label:template(label))
  group('backup-restore',backup)
 blocked=[x for x in results if x.get('status')=='blocked'];print('BLOCKED GROUPS',blocked,flush=True)
 if blocked:raise RuntimeError('One or more screenshot routes unverified')
finally:
 (path/'audit.json').write_text(json.dumps(results,indent=2))
 (path/'run.log').write_bytes(adb('logcat','-d'))
