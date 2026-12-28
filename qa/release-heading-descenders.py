"""Actual Lora descender proof on a disposable Android emulator. Baseline/candidate exact APKs."""
from pathlib import Path
import os,time,re,hashlib,json,subprocess as sp
from PIL import Image
import numpy as np
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=int(os.environ.get('QA_HEIGHT','844'));scale=float(os.environ.get('QA_FONT','1'))
tag=f'type-{W}x{H}-font-{scale:g}'
baseline=os.environ['WARD_HEADING_BASELINE'];candidate=os.environ.get('WARD_HEADING_CANDIDATE','out/Ward-Planner-React-Native.apk')
assert hashlib.sha256(Path(baseline).read_bytes()).hexdigest()==os.environ['WARD_HEADING_BASELINE_SHA256']
assert hashlib.sha256(Path(candidate).read_bytes()).hexdigest()==os.environ['WARD_HEADING_CANDIDATE_SHA256']
def start(apk,stage):
 start_home(apk,W,H,scale)
 for i in range(10):
  p=capture(tag+stage+f'-startup-{i}');t=hierarchy(p)
  notes=label(t,"What's new",True);close=label(t,'Close')
  if notes is not None:
   if close is not None and rect(close)[3]<H*2 and rect(close)[3]>rect(close)[1]:click_box(rect(close));continue
   scroll();continue
  if label(t,'Ward Program Planner',True) is not None or label(t,'New program') is not None:return
  time.sleep(.5)
 raise AssertionError('Dashboard missing')
def sample_title(stage,name,word,kind='g'):
 for i in range(8):
  p=capture(tag+stage+f'-{word}-{i}');tr=hierarchy(p);n=label(tr,name,True)
  if n is not None:
   x,y,r,b=rect(n);im=Image.open(p).convert('RGB');im.crop((max(0,x-6),max(0,y-6),min(im.width,r+6),min(im.height,b+8))).save(root/(tag+stage+'-'+word+'-closeup.png'))
   ocr=ocr_tree(p);word_node=label(ocr,word)
   if word_node is None:raise AssertionError('OCR word missing '+word)
   xx,yy,rr,bb=rect(word_node);w=rr-xx
   crop=np.asarray(im)[max(0,yy-4):min(im.height,bb+5),max(0,xx-2):min(im.width,rr+2),:]
   dark=(crop[:,:,0]<90)&(crop[:,:,1]<100)&(crop[:,:,2]<130)
   lo,hi=(round(w*.40),round(w*.63)) if kind=='g' else (round(w*.80),crop.shape[1])
   desc=np.where(dark[:,lo:hi])[0];others=np.where(np.concatenate([dark[:,:lo],dark[:,hi:]],axis=1))[0]
   assert len(desc) and len(others),'No dark glyph pixels in actual screenshot'
   depth=int(desc.max()-others.max());cap=int(others.max()-others.min());ratio=depth/max(1,cap)
   return {'screen':p.name,'word':word,'word_box':[xx,yy,rr,bb],'depth':depth,'capHeight':cap,'ratio':round(ratio,4)}
  time.sleep(.5)
 raise AssertionError('Heading not visible '+name)
proof={}
for stage,apk in [('before',baseline),('after',candidate)]:
 start(apk,stage)
 proof[stage]={'dashboard':sample_title(stage,'Ward Program Planner','Program')}
 # Generic serif heading audit on a separate route, not only the hero.
 tap('Navigation menu',tag+stage+'-menu',scrollable=False);tap('Programs',tag+stage+'-programs',scrollable=False);tap('Members',tag+stage+'-members')
 proof[stage]['directory']=sample_title(stage,'Member directory','directory','y')
(root/(tag+'-descender-proof.json')).write_text(json.dumps(proof,indent=2))
print('ACTUAL HEADING DESCENDER PROOF',json.dumps(proof),flush=True)
prior=proof['before']['dashboard']['ratio'];after=proof['after']['dashboard']['ratio']
assert after>=.33 and after>=prior-.025,(prior,after)
if prior<.33:assert after>=prior+.025,(prior,after)
assert proof['after']['directory']['depth']>0,'Directory y-descender missing'
print('PASS actual Lora title descenders, dashboard and directory',W,H,scale,flush=True)
