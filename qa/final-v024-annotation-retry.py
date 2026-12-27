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
def visible_button(t,name):
 el=match(t,name)
 assert el is not None,'Missing actual button '+name
 b=rect(el);assert len(b)==4 and b[2]>b[0] and b[3]>b[1],name
 return b
def editor():
 home();go('Sacrament Meeting','annotation-sacrament','Preview & print')
def assert_toolbar(stage,mode):
 t=capture(stage+'-toolbar')
 share=visible_button(t,'Share');preview=visible_button(t,'Preview & print' if mode=='edit' else 'Print / PDF');conduct=visible_button(t,'Conduct');backb=visible_button(t,'Back')
 density=2
 def width(b):return b[2]-b[0]
 def height(b):return b[3]-b[1]
 compact=W<=550 or float(SCALE)>1.25
 if compact:
  assert abs(width(share)-width(preview))<=2*density,'Unequal first-row button widths'
  assert abs(height(share)-height(preview))<=2*density,'Unequal first-row heights'
  assert abs(share[1]-preview[1])<=2*density,'First-row y alignment'
  assert abs(conduct[0]-share[0])<=2*density and abs(conduct[2]-preview[2])<=2*density,'Conduct not stretched across whole row'
  assert abs(height(conduct)-height(share))<=2*density,'Conduct row height differs'
  assert preview[0]-share[2]>=6*density and conduct[1]-share[3]>=6*density,'Buttons touch'
  assert share[1]-backb[3]<=14*density,'Back-to-buttons vertical gap too large'
 else:
  assert all(b[0]>=0 and b[2]<=W*2 for b in [share,preview,conduct]),'Toolbar extends beyond viewport'
 assert min(height(share),height(preview),height(conduct))>=44*density,'Tap target too small'
 results.append({'state':stage+'-toolbar-geometry','share':share,'preview':preview,'conduct':conduct,'back':backb,'compact':compact})
def toolbar():
 editor();assert_toolbar('editor','edit');press('Preview & print','annotation-preview');assert_toolbar('preview','preview');press('Back','annotation-back',scroll=False);capture('annotation-editor-return')
def day_buttons(t):
 out={}
 for node in nodes(t):
  if node.get('clickable')!='true' or not node.get('bounds'):continue
  label=(node.get('content-desc') or node.get('text') or '').strip()
  if re.fullmatch(r'(Sun|Mon|Tue|Wed|Thu|Fri|Sat)\b[^·]+ · (\d+|·)',label):
   b=rect(node)
   if len(b)==4 and b[2]>b[0] and b[3]>b[1]:out[label.split(',')[0].split()[0]]=(label,b)
 return out
def calendar():
 home();press('Programs','annotation-programs',scroll=False)
 t=capture('annotation-my-programs')
 ca=visible_button(t,'Calendar');me=visible_button(t,'Members')
 assert abs((ca[2]-ca[0])-(me[2]-me[0]))<=4,'Calendar/Members unequal widths'
 assert abs(ca[1]-me[1])<=4 and abs((ca[3]-ca[1])-(me[3]-me[1]))<=4,'Calendar/Members alignment'
 press('Calendar','annotation-calendar',scroll=False)
 t=capture('annotation-week-start')
 for scan in range(5):
  if match(t,'Previous week') is not None and match(t,'Next week') is not None:break
  swipe_observed(t,True);t=capture('annotation-week-nav-find-'+str(scan))
 a=visible_button(t,'Previous week');b=visible_button(t,'Next week')
 date=next((l for l in labels(t) if re.fullmatch(r'\d{4}-\d{2}-\d{2}',l)),None)
 assert date,'Actual week date missing'
 d=visible_button(t,date)
 assert abs((a[2]-a[0])-(b[2]-b[0]))<=4,'Week arrows unequal'
 assert abs(((a[0]+b[2])/2)-((d[0]+d[2])/2))<=4,'Week date not centered'
 assert abs(a[1]-b[1])<=4,'Week arrows y mismatch'
 results.append({'state':'annotation-week-nav-geometry','previous':a,'date':d,'next':b,'calendar':ca,'members':me})
 found={}
 for scan in range(7):
  t=capture('annotation-week-days-'+str(scan))
  for k,(label,bounds) in day_buttons(t).items():
   # Preserve the tallest actual observed bounding box (not a clipped edge).
   if k not in found or bounds[3]-bounds[1]>found[k][1][3]-found[k][1][1]:found[k]=(label,bounds)
  if len(found)==7:break
  swipe_observed(t,True)
 assert len(found)==7,'Missing day card '+str(found)
 widths=[b[2]-b[0] for _,b in found.values()]
 assert max(widths)-min(widths)<=4,'Day cards unequal width '+str(found)
 if W<720 or float(SCALE)>1.25:
  sat=found['Sat'][1];sun=found['Sun'][1];mon=found['Mon'][1]
  assert abs((sat[0]+sat[2])-(mon[0]+mon[2]))<=4,'Saturday lone row not centered'
 results.append({'state':'annotation-seven-days-geometry','days':found})
 # Tap actual observed Saturday through UI and verify selected state.
 press(found['Sat'][0],'annotation-select-saturday',scroll=True)
 t=capture('annotation-saturday-selected')
 el=match(t,found['Sat'][0])
 assert el is not None and el.get('selected')=='true','Saturday not selected'
 top('annotation-week-top')
 press('Next week','annotation-next-week',scroll=True);capture('annotation-next-week-open')
 press('Previous week','annotation-previous-week',scroll=True);capture('annotation-prev-week-open')

def program_card():
 home();press('Programs','annotation-card-programs',scroll=False)
 for scan in range(7):
  t=capture('annotation-card-list-'+str(scan))
  if all(match(t,l) is not None for l in ('Share','Edit','Conduct','Menu','Sacrament Meeting · Draft')):break
  swipe_observed(t,True)
 else:raise AssertionError('Program card actions not simultaneously visible')
 labels_now=labels(t)
 assert any('Attendance:' in l for l in labels_now),'Attendance line not separately exposed'
 # The actual clickable controls must fill the same left/right limits.
 sh,ed,co,me=[visible_button(t,l) for l in ('Share','Edit','Conduct','Menu')]
 def wi(b):return b[2]-b[0]
 def he(b):return b[3]-b[1]
 def aligned(a,b):return abs(a[1]-b[1])<=4 and abs(he(a)-he(b))<=4
 compact=W<=340 or float(SCALE)>1.25
 assert min(he(x) for x in (sh,ed,co,me))>=88,'Program action touch target too short'
 if compact:
  assert aligned(sh,ed) and aligned(co,me),'Uneven compact card action rows'
  assert max(map(wi,(sh,ed,co,me)))-min(map(wi,(sh,ed,co,me)))<=4,'Compact card slots not equal widths'
  assert abs(sh[0]-co[0])<=4 and abs(ed[2]-me[2])<=4,'Card rows do not stretch to identical edges'
  assert co[1]-sh[3]>=12 and ed[0]-sh[2]>=12 and me[0]-co[2]>=12,'Card controls touch'
 else:
  assert all(aligned(sh,x) for x in (ed,co,me)),'Card row items not aligned'
  assert abs(wi(ed)-wi(co))<=4 and abs(wi(sh)-wi(me))<=4,'Card control slots not balanced'
  assert min(ed[0]-sh[2],co[0]-ed[2],me[0]-co[2])>=12,'Card controls touch'
 title=visible_button(t,'Sacrament Meeting · Draft')
 assert title[3]<=min(sh[1],ed[1]),'Title overlaps actions'
 results.append({'state':'program-card-geometry','share':sh,'edit':ed,'conduct':co,'menu':me,'title':title,'compact':compact})
 capture('annotation-card-final')
 click(match(t,'Menu'));time.sleep(.8)
 men=capture('annotation-card-menu')
 assert match(men,'Duplicate') is not None or match(men,'Archive') is not None,'Menu did not expose actual actions'
 press('Menu','annotation-card-menu-close',scroll=True,up=False)
 press('Share','annotation-card-share',scroll=True,up=False)
 sharing=capture('annotation-card-share-open')
 for scan in range(6):
  if match(sharing,'Copy text') is not None:break
  assert 'Close' in labels(sharing),'Share dialog not exposed'
  swipe_observed(sharing,True);sharing=capture('annotation-card-share-scroll-'+str(scan))
 else:raise AssertionError('Share Copy text not reachable')
 press('Close','annotation-card-share-close',scroll=True,up=False)
 press('Edit','annotation-card-edit',scroll=True,up=False)
 assert match(capture('annotation-card-edit-open'),'Preview & print') is not None,'Edit did not open editor'

def modal():
 editor()
 press('Add item','annotation-add-item',partial=True)
 t=capture('annotation-modal-first')
 container=[rect(n) for n in nodes(t) if n.get('scrollable')=='true' and n.get('bounds')]
 assert container,'No observed modal scroll container'
 results.append({'state':'annotation-modal-scroll-bounds','containers':container})
 for scan in range(12):
  t=capture('annotation-modal-scroll-'+str(scan))
  custom=match(t,'Custom item')
  cancel=match(t,'Cancel')
  if custom is not None and cancel is not None:
   cb=rect(custom);db=rect(cancel)
   if cb[3]<=H*2-42 and db[3]<=H*2-42:break
  swipe_observed(t,True)
 else:raise RuntimeError('Last Custom item and Cancel not reachable inside modal')
 capture('annotation-modal-bottom')
 click(custom);time.sleep(.8);capture('annotation-custom-option-selected')
 press('Custom item','annotation-custom-item-in-agenda',partial=True,scroll=True,up=False)
 capture('annotation-custom-item-expanded')
 # Reopen and cancel the same long picker, without adding another item.
 press('Add item','annotation-add-again',partial=True)
 for scan in range(10):
  t=capture('annotation-modal-cancel-find-'+str(scan))
  cancel=match(t,'Cancel')
  if cancel is not None:click(cancel);time.sleep(.8);capture('annotation-modal-cancelled');return
  swipe_observed(t,True)
 raise RuntimeError('Cancel not reachable')

def manual_pause():
 editor();press('Conduct','pause-test-conduct',scroll=False)
 press('Teleprompter','pause-test-enter',scroll=True)
 # No idle-sensitive UIAutomator during animation. Use fresh screenshots for
 # all 3 controls, and tap the observed Pause immediately, before the end cue.
 t=ocr_tree('pause-test-before')
 e=match(t,'Scroll')
 assert e is not None,'Scroll not visually observed'
 click(e)
 for i in range(4):
  t=ocr_tree('pause-test-playing-'+str(i))
  p=match(t,'Pause')
  if p is not None:break
 else:raise AssertionError('Pause never visibly appeared')
 click(p)
 t=ocr_tree('pause-test-manually-stopped')
 assert match(t,'Scroll') is not None,'Manual Pause did not restore Scroll'
 time.sleep(1)
 next_tree=ocr_tree('pause-test-stopped-stable')
 assert match(next_tree,'Scroll') is not None,'Paused control unexpectedly restarted'
 # Check that the currently visible body does not move, using actual region
 # below control and above footer/navigation; ignore timer above this region.
 from PIL import Image,ImageChops
 first=Image.open(path/'pause-test-manually-stopped.png').convert('RGB')
 second=Image.open(path/'pause-test-stopped-stable.png').convert('RGB')
 b=rect(match(t,'Scroll'));y=b[3]+6
 region=(40,y,first.width-40,first.height-150)
 diff=ImageChops.difference(first.crop(region),second.crop(region))
 assert diff.getbbox() is None,'Script viewport moved after manual Pause'
 results.append({'state':'manual-teleprompter-pause','observed':'Pause appeared, tapped observed button, Scroll restored, script viewport unchanged'})

try:
 apk=pathlib.Path('out/Ward-Planner-React-Native.apk');expected=os.environ['AUDIT_APK_SHA256']
 assert hashlib.sha256(apk.read_bytes()).hexdigest()==expected
 print('Verified exact annotation APK',expected,flush=True)
 adb('install',str(apk));shell('wm','size',f'{W*2}x{H*2}');shell('wm','density','320')
 shell('settings','put','system','font_scale',SCALE);shell('settings','put','system','screen_off_timeout','2147483647')
 time.sleep(5);shell('logcat','-c')
 if os.environ.get('FUNCTION')=='calendar':
  group('balanced-seven-day-calendar',calendar)
 elif os.environ.get('FUNCTION')=='landscape':
  group('balanced-seven-day-calendar',calendar)
  group('balanced-full-width-program-list-card',program_card)
 elif os.environ.get('FUNCTION')=='pause':
  group('manual-teleprompter-pause',manual_pause)
 else:
  group('compact-program-toolbar-edit-and-preview',toolbar)
  group('balanced-seven-day-calendar',calendar)
  group('balanced-full-width-program-list-card',program_card)
  group('long-add-item-modal-reaches-last-option-and-cancel',modal)
 blocked=[x for x in results if x.get('status')=='blocked']
 if blocked:raise RuntimeError(str(blocked))
finally:
 (path/'audit.json').write_text(json.dumps(results,indent=2))
 (path/'run.log').write_bytes(adb('logcat','-d'))
