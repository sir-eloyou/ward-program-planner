"""Exercise a release APK on a clean synthetic Android emulator.
Recover only from the emulator's Quickstep/launcher ANR, never app failures.
"""
import subprocess as sp, time, pathlib, xml.etree.ElementTree as ET, re, csv, io
path=pathlib.Path("screens")
path.mkdir(exist_ok=True)
PKG='com.angelocaringal.wardplanner.nativepreview'
ACTIVITY=PKG+'/.MainActivity'
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT)
def shell(*args):return adb("shell",*args).decode()
capture_source={}
def ocr_tree(k):
 # Fast visual observation on continuously updated timer screens; bounds are
 # derived from the current screenshot, never the old accessibility dump.
 png=path/(k+'.png')
 png.write_bytes(adb('exec-out','screencap','-p'))
 raw=sp.check_output(['tesseract',str(png),'stdout','--psm','11','tsv'],stderr=sp.DEVNULL).decode()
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
     result=sp.check_output(['tesseract',str(output),'stdout','--psm','7','tsv'],stderr=sp.DEVNULL).decode()
     (path/(k+'-button-contrast.tsv')).write_text(result)
     for r in csv.DictReader(io.StringIO(result),delimiter='\t'):
      label=(r.get('text') or '').strip()
      conf=float(r.get('conf') or -1)
      if label.casefold() in ('scroll','pause') and conf>=60:
       add(label,(left,top,right,bottom),conf)
       print('Fresh contrasted OCR',label,conf,(left,top,right,bottom),flush=True)
 capture_source[k]='fresh screenshot OCR'
 (path/(k+'.xml')).write_text(ET.tostring(root,encoding='unicode'))
 return root
def snap(k):
 time.sleep(0.6)
 dynamic=k.startswith(('conduct','teleprompter','scrolling','paused','sections','edit-conduct-after','back-to-conduct'))
 if dynamic:return ocr_tree(k)
 # Delete previous dump so a timer/ANR/idle failure can never serve stale XML.
 shell('rm','-f','/sdcard/window.xml')
 result=shell('uiautomator','dump','/sdcard/window.xml')
 try:
  if 'dumped to' not in result.lower():raise AssertionError(result.strip())
  xml=shell('cat','/sdcard/window.xml')
  tree=ET.fromstring(xml)
 except (sp.CalledProcessError,ET.ParseError,AssertionError) as err:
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
try:
 adb('install','out/Ward-Planner-React-Native.apk')
 # 390 logical pixels without the expensive 1080x2337 framebuffer resize.
 shell('wm','size','780x1688')
 shell('wm','density','320')
 shell('settings','put','system','screen_off_timeout','2147483647')
 time.sleep(10)
 # Do not send MENU / keyevent 82 again: emulator-runner has already unlocked.
 print(shell('am','start','-W','-n',ACTIVITY))
 time.sleep(3)
 tap('Got it','notice',startup=True)
 tap('Sacrament Meeting','dashboard')
 tap('Preview & print','editor')
 tap('Back','preview')
 tap('Share','edit-share')
 transition('Close','share','Conduct')
 transition('Conduct','edit-conduct','Teleprompter')
 transition('Teleprompter','conduct','Scroll')
 transition('Scroll','teleprompter','Pause')
 time.sleep(2)
 transition('Pause','scrolling','Scroll')
 transition('Sections','paused','Teleprompter')
 section_tree=snap('sections')
 assert find(section_tree,'Edit') is not None, 'Sections should return to Conduct screen'
 assert find(section_tree,'Teleprompter') is not None
 # Use hardware Back from Conduct to editor and then its Back to Dashboard.
 shell('input','keyevent','4')
 time.sleep(2)
 assert find(snap('return-editor'),'Preview & print') is not None, 'Back did not return to editor'
 transition('Back','return-dashboard','Sacrament Meeting')
 assert shell('pidof '+PKG).strip(), 'Planner process must remain alive'
 print('PASS Android UI: advisory, dashboard, Sacrament, preview, share, conduct, teleprompter, Scroll/Pause, sections and Back',flush=True)
 print('Observation sources:',capture_source,flush=True)
finally:
 (path/'run.log').write_bytes(adb('logcat','-d'))
