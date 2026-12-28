"""Actual Android emulator launcher before/after proof for approved B icon.
No physical phone or real records. OEM mask simulations are separate source proof.
"""
from pathlib import Path
import os,time,hashlib,json,re,subprocess as sp,xml.etree.ElementTree as ET
from PIL import Image
import cv2,numpy as np
W=int(os.environ['QA_WIDTH']);H=int(os.environ['QA_HEIGHT'])
root=Path('screens');root.mkdir(exist_ok=True)
pkg='com.angelocaringal.wardplanner.nativepreview'
tag=f'launcher-{W}x{H}'
def adb(*args):return sp.check_output(['adb',*args],stderr=sp.STDOUT,timeout=90)
def sh(*args):return adb('shell',*args).decode()
def capture(name):
 time.sleep(.6);p=root/(tag+'-'+name+'.png');p.write_bytes(adb('exec-out','screencap','-p'));return p
def tree(p):
 try:
  sh('rm','-f','/data/local/tmp/ward-launcher-ui.xml')
  sh('uiautomator','dump','/data/local/tmp/ward-launcher-ui.xml')
  raw=sh('cat','/data/local/tmp/ward-launcher-ui.xml');p.with_suffix('.xml').write_text(raw);return ET.fromstring(raw)
 except (sp.CalledProcessError,sp.TimeoutExpired,ET.ParseError):return ET.Element('empty')
def box(n):
 q=list(map(int,re.findall(r'\d+',n.get('bounds',''))))
 return tuple(q) if len(q)==4 else None
def labels(t):
 return [(n,(n.get('text') or '')+' '+(n.get('content-desc') or '')) for n in t.iter('node')]
def target(t):
 candidates=[(n,v) for n,v in labels(t) if re.search(r'\bWard\s+(Program|Planner|Progr)',v,re.I) and box(n) and n.get('package')!=pkg]
 return candidates[0][0] if candidates else None
def click(b):
 x,y,r,d=b;sh('input','tap',str((x+r)//2),str((y+d)//2))
def open_drawer():
 sh('input','keyevent','KEYCODE_HOME');time.sleep(1.4)
 sh('input','swipe',str(W),str(int(H*1.82)),str(W),str(int(H*.35)),'450');time.sleep(1)
def measure(p,n):
 im=Image.open(p).convert('RGB');rgb=np.asarray(im).astype(np.int16);x,y,r,b=box(n)
 # The icon is located inside its accessibility item. If the launcher exposes
 # just a label, extend only upward and horizontally around that known label.
 cx=(x+r)//2;roi=(max(0,cx-80),max(0,y-125),min(im.width,cx+80),min(im.height,b+4))
 rx,ry,rr,rb=roi;part=rgb[ry:rb,rx:rr]
 navy=np.max(np.abs(part-[21,54,80]),axis=2)<=26
 gold=(np.max(np.abs(part-[245,212,146]),axis=2)<=40)
 n0,_,stats,_=cv2.connectedComponentsWithStats(navy.astype(np.uint8))
 candidates=[]
 for bx,by,bw,bh,area in stats[1:]:
  if 20<=bw<=150 and 20<=bh<=150 and area>=170 and abs((bx+bw/2)-(cx-rx))<42:
   gp=gold[by:by+bh,bx:bx+bw];ys,xs=np.where(gp)
   if len(xs)>8:
    candidates.append((area,(int(bx+rx),int(by+ry),int(bx+bw+rx),int(by+bh+ry)),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1),int(gp.sum())))
 if not candidates:return None
 area,bb,gw,gh,ga=max(candidates)
 # Crop an outer rectangle showing the launcher frame, not merely inner navy.
 x0,y0,x1,y1=bb;pad=round(max(x1-x0,y1-y0)*.35)
 crop=im.crop((max(0,x0-pad),max(0,y0-pad),min(im.width,x1+pad),min(im.height,y1+pad)))
 crop.save(p.with_name(p.stem+'-icon-closeup.png'))
 return {'screen':p.name,'labelBounds':list(box(n)),'navyBounds':list(bb),'navyArea':int(area),'goldWidthPx':gw,'goldHeightPx':gh,'goldArea':ga,'crop':p.stem+'-icon-closeup.png'}
def find_icon(stage):
 open_drawer()
 for attempt in range(11):
  p=capture(stage+'-drawer-'+str(attempt));t=tree(p);n=target(t)
  if n is not None:
   m=measure(p,n)
   if m:return m,n
  if attempt==2:
   # If a launcher provides local app search, enter only the known app name.
   search=next((el for el,v in labels(t) if box(el) and re.search('Search apps|Search your phone|Search app',v,re.I)),None)
   if search is not None:
    click(box(search));sh('input','text','Ward');time.sleep(1)
    continue
  sh('input','swipe',str(W),str(int(H*1.54)),str(W),str(int(H*.52)),'360')
 raise AssertionError('Actual launcher Ward Program Planner item/color mark not found; screenshots retained')
def installed_launch():
 for _ in range(8):
  t=sh('dumpsys','activity','activities')
  if re.search(r'(?:mResumedActivity|topResumedActivity).*'+re.escape(pkg),t):return True
  time.sleep(.8)
 return False
sh('wm','size',f'{W*2}x{H*2}');sh('wm','density','320')
sh('settings','put','system','screen_off_timeout','2147483647')
sh('svc','wifi','disable');sh('svc','data','disable')
sh('cmd','connectivity','airplane-mode','enable')
proof={}
for stage,apk in [('before','out/baseline-v0.2.9.apk'),('after','out/Ward-Planner-React-Native.apk')]:
 sha=hashlib.sha256(Path(apk).read_bytes()).hexdigest()
 assert sha==os.environ['WARD_LAUNCHER_BASELINE_SHA256' if stage=='before' else 'WARD_LAUNCHER_CANDIDATE_SHA256']
 try:adb('uninstall',pkg)
 except sp.CalledProcessError:pass
 adb('install',apk);time.sleep(2)
 m,n=find_icon(stage);proof[stage]={'sha256':sha,**m}
 click(box(n));assert installed_launch(),'Tapped actual launcher item but app did not launch'
 capture(stage+'-app-launched')
 sh('input','keyevent','KEYCODE_HOME')
proof['launcherHome']=sh('cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.HOME').strip()
proof['overlayInventory']=sh('cmd','overlay','list','--user','0')
# Actual app label, icon and launch observed. OEM shape controls may not exist:
# mask circle/squircle/round square are separately and explicitly simulated in
# source QA; do not claim actual OEM mask changes when absent.
proof['actualLauncherEvidence']=True
(root/(tag+'-proof.json')).write_text(json.dumps(proof,indent=2))
print('ACTUAL LAUNCHER BEFORE AFTER',json.dumps({k:v for k,v in proof.items() if k!='overlayInventory'}),flush=True)
before,after=proof['before'],proof['after']
assert after['goldWidthPx']>=before['goldWidthPx']*.95,'Actual new gold chapel unexpectedly smaller'
assert after['navyArea']>=before['navyArea']*.95,'Actual new navy background unexpectedly smaller'
print('PASS actual Android launcher Ward icon observed before/after and app opens',W,H,flush=True)
