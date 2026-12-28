"""Actual compact centered footer review on the signed emulator test APK."""
from pathlib import Path
import os,time,json
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=int(os.environ.get('QA_HEIGHT','844'));scale=float(os.environ.get('QA_FONT','1'))
tag=f'footer-compact-{W}x{H}-font-{scale:g}'
start_home('out/Ward-Planner-React-Native.apk',W,H,scale)
for i in range(8):
 p=capture(tag+'-startup-'+str(i));t=hierarchy(p)
 if label(t,"What's new",True) is not None and label(t,'Close') is not None:click_box(rect(label(t,'Close')));continue
 if label(t,'Ward Program Planner',True) is not None or label(t,'New program') is not None:break
 time.sleep(.5)
else:raise AssertionError('Dashboard missing')
for i in range(20):
 p=capture(tag+'-scroll-'+str(i));t=hierarchy(p)
 credit=label(t,'Vibecoded by Angelo Caringal',True);mail=label(t,'Email angelobcaringal@gmail.com');git=label(t,'GitHub project repository')
 privacy=label(t,'Stored locally · Unofficial app',True)
 if all([credit is not None,mail is not None,git is not None,privacy is not None]):
  members=[rect(x) for x in [privacy,credit,mail,git]]
  # Visual order, icon-only targets, centered stacked rather than one long link.
  pb,cb,eb,gb=members
  assert pb[1]<=cb[1]<=eb[1] and abs((eb[1]+eb[3])-(gb[1]+gb[3]))<=8,members
  assert eb[2]<=gb[0] and min(eb[2]-eb[0],gb[2]-gb[0],eb[3]-eb[1],gb[3]-gb[1])>=88,members
  width=W*2
  assert abs((eb[0]+gb[2])/2-width/2)<18,members
  assert (gb[3]-pb[1])/2<180,members
  capture(tag+'-actual-footer')
  (root/(tag+'-proof.json')).write_text(json.dumps({'privacy':pb,'credit':cb,'email':eb,'github':gb},indent=2))
  print('PASS actual centered stacked footer and accessible icon-only actions',W,H,flush=True);break
 scroll()
else:raise AssertionError('Compact footer or authenticated labels not visible')
