"""Exercise a release APK on a clean synthetic Android emulator.
Recover only from the emulator's Quickstep/launcher ANR, never app failures.
"""
import subprocess as sp, time, pathlib, xml.etree.ElementTree as ET, re
path=pathlib.Path("screens")
path.mkdir(exist_ok=True)
PKG='com.angelocaringal.wardplanner.nativepreview'
ACTIVITY=PKG+'/.MainActivity'
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT)
def shell(*args):return adb("shell",*args).decode()
def snap(k):
 time.sleep(0.6)
 (path/(k+'.png')).write_bytes(adb('exec-out','screencap','-p'))
 shell('uiautomator','dump','/sdcard/window.xml')
 xml=shell('cat','/sdcard/window.xml')
 (path/(k+'.xml')).write_text(xml)
 return ET.fromstring(xml)
def nodes(tree):
 return list(tree.iter('node'))
def labels(tree):
 return [v for n in nodes(tree) for v in (n.get('text'),n.get('content-desc')) if v]
def click(el):
 x,y,X,Y=map(int,re.findall(r'\d+',el.get('bounds')))
 shell('input','tap',str((x+X)//2),str((y+Y)//2))
def find(tree,label):
 return next((n for n in nodes(tree) if label in [n.get('text'),n.get('content-desc')]),None)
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
  if recover_launcher(tree,k):continue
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
 tap('Scroll','teleprompter')
 time.sleep(2)
 tap('Pause','scrolling')
 tap('Sections','paused')
 snap('sections')
 assert shell('pidof '+PKG).strip(), 'Planner process must remain alive'
 print('PASS Android UI: advisory, dashboard, Sacrament, preview, share, conduct, teleprompter, sections',flush=True)
finally:
 (path/'run.log').write_bytes(adb('logcat','-d'))
