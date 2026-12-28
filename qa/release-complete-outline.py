"""Actual Android review screenshots, full-painted original ridge; no real records."""
from pathlib import Path
import os,time,hashlib,json
from PIL import Image
import cv2,numpy as np
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ['QA_WIDTH']);H=int(os.environ['QA_HEIGHT']);scale=float(os.environ['QA_FONT'])
tag=f'painted-{W}x{H}-font-{scale:g}'
apk='out/Ward-Planner-React-Native.apk'
start_home(apk,W,H,scale)
for i in range(8):
 p=capture(tag+f'-startup-{i}');tr=hierarchy(p)
 close=label(tr,'Close')
 notes=label(tr,"What's new",True)
 if notes is not None:
  if close is not None:
   xy=rect(close)
   if xy[2]>xy[0] and xy[3]>xy[1] and xy[3]<H*2:click_box(xy);continue
  scroll();continue
 if label(tr,'Ward Program Planner',True) is not None or label(tr,'New program') is not None:break
 time.sleep(.6)
else:raise AssertionError('Dashboard not visible')
# Take the actual top screenshot, then verify all distinctive source parts by
# template matching the exact pinned original-artwork derivative at its
# expected full-width render size. The 844x390 landscape intentionally scrolls.
p=capture(tag+'-top')
original=Image.open('mobile/valley-ridge.webp').convert('RGBA')
assert original.size==(1372,778)
assert hashlib.sha256(Path('mobile/valley-ridge.webp').read_bytes()).hexdigest()=='91c09e6b2ea1988732261e191cab2bc96290736d77b023078231248eb1582535'
canvas=Image.new('RGB',original.size,'#fff6e7');canvas.paste(original,(0,0),original)
margin=12 if W<=360 else 16
expected=round((min(W,1140)-2*margin)*2)
regions={'complete-leaf-canopy':(1178,0,1370,145),'left-painted-valley':(8,374,172,534),'steeple-and-ridge':(950,79,1095,276),'chapel':(825,344,1215,594),'foreground-right':(1135,629,1360,760)}
best={k:{'score':-1} for k in regions}
for n in range(9):
 p=capture(tag+f'-art-{n}');shot=cv2.imread(str(p));h,w=shot.shape[:2]
 assert abs(w-W*2)<=2 and abs(h-H*2)<=2,(w,h,W,H)
 for key,reg in regions.items():
  for target in [expected-2,expected,expected+2]:
   scaleX=target/1372
   template=canvas.resize((target,round(778*scaleX)),Image.Resampling.BILINEAR)
   rect2=tuple(round(v*scaleX) for v in reg)
   sample=cv2.cvtColor(np.asarray(template.crop(rect2)),cv2.COLOR_RGB2BGR)
   if sample.shape[0]>=h or sample.shape[1]>=w:continue
   scores=cv2.matchTemplate(shot,sample,cv2.TM_CCOEFF_NORMED)
   _,score,_,xy=cv2.minMaxLoc(scores)
   origin_x=xy[0]-rect2[0]
   # Accurate full-width geometry: cannot accidentally match a shrunken or centered panel.
   if abs(origin_x-margin*2)<=8 and score>best[key]['score']:
    best[key]={'score':round(float(score),4),'png':p.name,'origin_x':origin_x,'source_width_px':target,'matched_box':[xy[0],xy[1],xy[0]+sample.shape[1],xy[1]+sample.shape[0]]}
 if all(v['score']>=.75 for v in best.values()):break
 # Small real swipe, including landscape; retain overlap so the steeple and
 # lower edges can each be observed even if the art exceeds the viewport.
 sh('input','swipe',str(W),str(int(H*1.50)),str(W),str(int(H*.75)),'450')
print('PAINTED ART EVIDENCE',json.dumps(best),flush=True)
(root/(tag+'-proof.json')).write_text(json.dumps({'width':W,'height':H,'fontScale':scale,'apkSha256':hashlib.sha256(Path(apk).read_bytes()).hexdigest(),'art':best},indent=2))
assert all(v['score']>=.75 for v in best.values()),best
for key in ['complete-leaf-canopy','steeple-and-ridge']:
 v=best[key];Image.open(root/v['png']).crop(tuple(v['matched_box'])).save(root/(tag+'-'+key+'-closeup.png'))
for _ in range(10):scroll(False)
tap('New program',tag+'-new-program')
p=capture(tag+'-templates');tr=hierarchy(p)
assert label(tr,'Templates',True) is not None or label(tr,'Sacrament Meeting',True) is not None,'New program action failed'
print('PASS actual Android full-width painted art at original aspect, steeple/chapel/left/foreground, New program',W,H,flush=True)
