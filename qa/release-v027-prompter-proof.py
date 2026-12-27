"""Actual isolated Android screen/contact-sheet proof for the three approved native UI revisions."""
from pathlib import Path
import os,time,re
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
start_home('out/Ward-Planner-React-Native.apk',W,H,1.3 if W==320 else 1)
name=f'ui-{W}'
def snap(suffix):return namespace['snap'](name+'-'+suffix)
def visible(n):
 try:
  x,y,x2,y2=tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
  return n.get('package')==pkg and x2>x+8 and y2>y+8 and x>=0 and x2<=W*2 and y>=0 and y2<=H*2-10
 except ValueError:return False
def observed_nodes(t,label,partial=False):
 q=label.casefold()
 return [n for n in t.iter('node') if visible(n) and any((q in (n.get(k) or '').casefold() if partial else q==(n.get(k) or '').casefold().strip()) for k in ('content-desc','text'))]
def tap_static(label,suffix,scrollable=True,partial=False):
 for i in range(12):
  t=snap(suffix+'-visible-'+str(i))
  nodes=observed_nodes(t,label,partial)
  if nodes:
   n=next((n for n in nodes if n.get('clickable')=='true'),nodes[0]);namespace['click'](n);time.sleep(.8);return
  if scrollable:scroll()
  else:time.sleep(.7)
 raise AssertionError('No visible positive-bounds actual control: '+label)
def press(label,suffix):tap_static(label,suffix,False)
def show_route(route):
 press('Navigation menu','open-'+route);press(route,'choose-'+route);return snap(route.lower())
def locate(label,suffix,*,partial=False,limit=12):
 for i in range(limit):
  t=snap(suffix+'-'+str(i));nodes=observed_nodes(t,label,partial)
  if nodes:return t,nodes[0]
  scroll()
 raise AssertionError('Visible control missing: '+label)

def exact_button(caption,suffix):
 for attempt in range(5):
  p=capture(name+'-'+suffix+'-'+str(attempt))
  # Prefer semantic element while per-second timer renders. If UIA idles out,
  # use OCR on fresh visible screenshot and each actual light button crop.
  t=hierarchy(p)
  el=label(t,caption)
  if el is not None:
   b=rect(el)
   if b[2]>b[0]+8 and b[3]>b[1]+8:click_box(b);return
  rgb=cv2.imread(str(p))
  mask=(rgb.min(axis=2)>205).astype(np.uint8)*255
  n,l,stats,c=cv2.connectedComponentsWithStats(mask)
  for x,y,w,h,a in stats[1:]:
   if 65<=w<=W*2*.95 and 45<=h<=180 and a>=2500:
    crop=p.with_name(p.stem+f'-crop-{x}-{y}.png');Image.open(p).crop((int(x),int(y),int(x+w),int(y+h))).resize((int(w*2),int(h*2))).save(crop)
    out=sp.check_output(['tesseract',str(crop),'stdout','--psm','7'],stderr=sp.DEVNULL,timeout=15).decode().strip()
    if out.casefold()==caption.casefold():
     print('observed actual button crop',caption,x,y,w,h,flush=True);click_box((int(x),int(y),int(x+w),int(y+h)));return
  time.sleep(.4)
 raise AssertionError('No observed actual button: '+caption)
tap_static('Sacrament Meeting','new-meeting')
tap_static('Conduct','conduct-open',False)
icon('moon',name+'-night-toggle')
# Existing Conduct opens with section view and Teleprompter button.
tap('Teleprompter',name+'-prompter-open',dynamic=True,scrollable=False)
capture(name+'-teleprompter-dark')
# Actual Scroll/Pause animation control is optional to inspect with OCR.
tap('Scroll',name+'-scroll-start',dynamic=True,scrollable=False)
time.sleep(1.8);capture(name+'-teleprompter-scrolling')
tap('Pause',name+'-scroll-stop',dynamic=True,scrollable=False)
capture(name+'-teleprompter-paused')
exact_button('Sections','sections-return')
p=capture(name+'-sections-restored')
t=hierarchy(p)
assert label(t,'Teleprompter') is not None or label(ocr_tree(p),'Teleprompter') is not None,'Sections did not return to normal section view'
print('PASS exact pinned Teleprompter Scroll/Pause and Sections return at',W,flush=True)
