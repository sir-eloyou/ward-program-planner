import subprocess as sp, time, pathlib, xml.etree.ElementTree as ET, re
path=pathlib.Path("screens")
path.mkdir(exist_ok=True)
def adb(*args):return sp.check_output(["adb",*args])
def shell(*args):return adb("shell",*args).decode()
def snap(k):
 time.sleep(1)
 (path/(k+'.png')).write_bytes(adb('exec-out','screencap','-p'))
 shell('uiautomator','dump','/sdcard/window.xml')
 xml=shell('cat','/sdcard/window.xml')
 (path/(k+'.xml')).write_text(xml)
 return ET.fromstring(xml)
def tap(label,k):
 for retry in range(5):
  tree=snap(k)
  for el in tree.iter('node'):
   if label in [el.get('text'),el.get('content-desc')]:
    x,y,X,Y=map(int,re.findall(r'\d+',el.get('bounds')))
    shell('input','tap',str((x+X)//2),str((y+Y)//2));return
  if retry>1 and not shell('pidof com.angelocaringal.wardplanner.nativepreview || true').strip():raise Exception('stopped')
  if label=='Got it':
   if retry==1: print(shell('am','start','-W','-n','com.angelocaringal.wardplanner.nativepreview/.MainActivity'))
   time.sleep(2)
  else:shell('input','swipe','500','1580','500','640','350')
 raise Exception(label)
try:
 adb('install','out/Ward-Planner-React-Native.apk')
 shell('wm','size','1080x2337')
 shell('wm','density','443')
 shell('input','keyevent','82')
 time.sleep(5)
 print(shell('am','start','-W','-n','com.angelocaringal.wardplanner.nativepreview/.MainActivity'))
 time.sleep(4)
 tap('Got it','notice')
 tap('Sacrament Meeting','dashboard')
 tap('Preview & print','editor')
 tap('Back','preview')
 tap('Share','edit-share')
 tap('Close','share')
 tap('Conduct','edit-conduct')
 tap('Teleprompter','conduct')
 tap('Scroll','teleprompter')
 time.sleep(2)
 tap('Pause','scrolling')
 tap('Sections','paused')
 snap('sections')
finally:
 (path/'run.log').write_bytes(adb('logcat','-d'))
