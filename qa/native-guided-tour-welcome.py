"""Real Android UI audit; disposable offline emulator only. Silent screen recording."""
from pathlib import Path
import os,subprocess as sp,time,re
source=Path("qa/release-v026-consolidated.py").read_text().split("def cy(rect):")[0]
exec(compile(source,"qa/release-v026-consolidated.py","exec"))
W=int(os.environ.get("QA_WIDTH","390"));H=int(os.environ.get("QA_HEIGHT","844"));scale=float(os.environ.get("QA_SCALE","1"))
apk="out/Ward-Planner-React-Native.apk"
tag=f"tour-{W}x{H}-{scale}"
names=["Create a program","Choose a template","Edit assignments","Preview and share","Conduct the meeting","Record attendance"]
targets=["New program","Sacrament Meeting","Presiding","Share","Remaining","Attendance"]
def observed(text,suffix,partial=False):
 for i in range(4):
  p=capture(tag+"-"+suffix+"-"+str(i));tree=hierarchy(p)
  found=label(tree,text,partial)
  if found is not None:return found
  found=label(ocr_tree(p),text,partial)
  if found is not None:return found
  time.sleep(.3)
 raise AssertionError("Missing actual "+text+" at "+suffix)
def tap_visible(text,suffix,partial=False):
 click_box(rect(observed(text,suffix,partial)))
def guide_tap(text,suffix):
 # Use fresh native accessibility exact clickable label first. Dynamic timer
 # may prevent hierarchy-idle; use only screenshot-proven bottom controls.
 for i in range(5):
  p=capture(tag+"-"+suffix+"-guide-"+str(i));image=Image.open(p)
  tree=hierarchy(p)
  matches=[n for n in tree.iter("node") if n.get("clickable")=="true" and any((n.get(k) or "").casefold()==text.casefold() for k in ("text","content-desc")) and rect(n)[1]>=image.height*.60]
  if matches:click_box(rect(max(matches,key=lambda n:rect(n)[1])));return
  rgb=np.array(image.convert("RGB"));height,width=rgb.shape[:2]
  if text in ("Next","Finish"):
   # Actual primary action uses navy blue. Connected component gives its
   # exact bounds at this viewport, then crop-specific OCR confirms label.
   mask=(np.max(np.abs(rgb.astype(int)-np.array([25,81,118])),axis=2)<12).astype(np.uint8)
   _,_,stats,_=cv2.connectedComponentsWithStats(mask)
   for x,y,w,h,area in stats[1:]:
    if y<height*.60 or w<width*.10 or h<38 or area<w*h*.65:continue
    crop=Image.fromarray(rgb[y:y+h,x:x+w]).convert("L").point(lambda v:0 if v>180 else 255)
    q=p.with_name(p.stem+"-primary-crop.png");crop.save(q)
    raw=sp.check_output(["tesseract",str(q),"stdout","--psm","7"],stderr=sp.DEVNULL).decode()
    if re.search(r"\b"+re.escape(text)+r"\b",raw,re.I):click_box((int(x),int(y),int(x+w),int(y+h)));return
  # Outline controls are dark on white; OCR only bottom region to exclude
  # instructional sentence and example controls.
  y0=int(height*.60);q=p.with_name(p.stem+"-bottom.png");image.crop((0,y0,width,height)).save(q)
  for n in ocr_tree(q).iter("node"):
   if (n.get("text") or "").casefold()==text.casefold():
    x,y,x2,y2=rect(n);click_box((x,y+y0,x2,y2+y0));return
  time.sleep(.3)
 raise AssertionError("Actual bottom guide button not found "+text)
def step(i):
 time.sleep(.8);p=capture(tag+f"-step-{i+1}")
 title=label(ocr_tree(p),names[i],True)
 if title is None:
  # Full-screen OCR can miss the bottom instruction heading among multiple
  # controls. Prove it in the actual coach panel crop, not a synthetic label.
  im=Image.open(p);sw,shh=im.size
  q=p.with_name(p.stem+"-instruction-title.png")
  im.crop((int(sw*.575),int(shh*.15),sw,int(shh*.9)) if W>H else (0,int(shh*.65),sw,int(shh*.94))).save(q)
  raw=sp.check_output(["tesseract",str(q),"stdout","--psm","6"],stderr=sp.DEVNULL).decode()
  title=names[i].casefold() in re.sub(r"\s{1,}"," ",raw.casefold())
 assert title is not None and title is not False,"Guide title missing from rendered screenshot "+names[i]
 # The coach mark must appear in the actual native screen; if the device
 # renders small OCR glyphs differently, also verify the gold border pixels.
 rgb=np.array(Image.open(p).convert("RGB"));mask=(abs(rgb[:,:,0].astype(int)-174)<8)&(abs(rgb[:,:,1].astype(int)-123)<8)&(abs(rgb[:,:,2].astype(int)-37)<8)
 assert int(mask.sum())>100,"Highlighted native UI target missing "+names[i]
 if W>H:
  # Verify actual target content in the left sample pane, not instructional
  # copy on the right. This catches the prior landscape clipping regression.
  words=["New program","Sacrament","Presiding","Share","Remaining","Attendance"]
  q=p.with_name(p.stem+"-sample-pane.png")
  image=Image.open(p);sw,shh=image.size
  image.crop((0,int(shh*.10),int(sw*.575),int(shh*.89))).save(q)
  sample_tree=ocr_tree(q)
  found=label(sample_tree,words[i],True)
  if found is None:
   # Isolate the actually visible gold-highlighted target from the watercolor
   # and invert dark buttons before line OCR. No assertion on instructional copy.
   part=mask[:, :int(sw*.575)].astype(np.uint8)
   _,_,stats,_=cv2.connectedComponentsWithStats(part)
   candidates=sorted((tuple(map(int,k)) for k in stats[1:] if k[2]>60 and k[3]>40),key=lambda k:k[4],reverse=True)
   normalized=lambda v:re.sub(r"[^a-z0-9]+"," ",v.casefold()).strip()
   for k,(x,y,w,h,area) in enumerate(candidates[:4]):
    focus=image.crop((x,y,x+w,y+h)).convert("L")
    for inverted in (False,True):
     from PIL import ImageOps
     crop=ImageOps.invert(focus) if inverted else focus
     f=p.with_name(p.stem+f"-coach-{k}-{inverted}.png");crop.save(f)
     raw=sp.check_output(["tesseract",str(f),"stdout","--psm","6"],stderr=sp.DEVNULL).decode()
     if normalized(words[i]) in normalized(raw):found=True;break
    if found is not None:break
  assert found is not None,"Actual landscape target not readable: "+words[i]
 print("PASS native guided step",i+1,names[i],flush=True)
def launch():
 sh("am","force-stop",pkg);sh("am","start","-W","-n",pkg+"/.MainActivity");time.sleep(4)
 for _ in range(5):
  p=capture(tag+"-restart");tree=hierarchy(p)
  if label(tree,"Got it") is not None:click_box(rect(label(tree,"Got it")));time.sleep(.8);continue
  if label(tree,"Navigation menu",True) is not None or label(tree,"Ward Planner",True) is not None:return
  time.sleep(.8)
 raise AssertionError("App not visible after restart")
def dismiss_notes():
 p=capture(tag+"-release-note-check");tree=hierarchy(p)
 if label(tree,"What's new",True) is not None or label(ocr_tree(p),"What's new",True) is not None:
  # System Back invokes the existing Dialog onRequestClose even when a
  # landscape large-font Close button lies below the modal's visible fold.
  sh("input","keyevent","4");time.sleep(.8)
def fresh_prepare(reduced=False):
 adb("install","-r",apk);sh("pm","clear",pkg)
 sh("wm","size",f"{W*2}x{H*2}");sh("wm","density","320")
 sh("settings","put","system","font_scale",str(scale))
 sh("settings","put","system","screen_off_timeout","2147483647")
 sh("svc","wifi","disable");sh("svc","data","disable");sh("cmd","connectivity","airplane-mode","enable")
 for key in ("animator_duration_scale","window_animation_scale","transition_animation_scale"):sh("settings","put","global",key,"0" if reduced else "1")
 namespace["W"]=W;namespace["H"]=H
def fresh_launch():
 for i in range(8):
  sh("am","start","-W","-n",pkg+"/.MainActivity");time.sleep(3)
  p=capture(tag+f"-welcome-launch-{i}");tree=hierarchy(p)
  if label(tree,"Start tour") is not None:
   assert label(tree,"Navigation menu",True) is None,"Dashboard appeared before welcome choice"
   assert label(tree,"Welcome to Ward Planner",True) is not None
   return
  if label(tree,"Quickstep isn't responding",True) is not None:
   close=label(tree,"Close app")
   if close is not None:click_box(rect(close));time.sleep(1)
  sh("am","force-stop",pkg)
 raise AssertionError("Standalone welcome not visible")
fresh_prepare()
record=None
fresh_launch()
# Start recording only after visible standalone welcome, so encoder startup cannot
# interfere with emulator app launch and Quickstep.
if W in (390,768,844,1024):
 size="780x1688" if W==390 else "1152x1536" if W==768 else "1688x780" if W==844 else "1536x900"
 record=sp.Popen(["adb","shell","screenrecord","--size",size,"--bit-rate","6000000","--time-limit","150","/sdcard/ward-guided-tour.mp4"],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
 time.sleep(.5)
try:
 welcome=capture(tag+"-standalone-welcome")
 rgb=np.array(Image.open(welcome).convert("RGB"));navy=np.max(np.abs(rgb.astype(int)-np.array([21,54,80])),axis=2)<12
 assert int(navy.sum())>rgb.shape[0]*rgb.shape[1]*.55,"Welcome must occupy the standalone navy screen"
 tap_visible("Start tour","start")
 for i in range(6):
  step(i)
  if i==2:
   guide_tap("Back","back");step(1);guide_tap("Next","back-next");step(2)
  guide_tap("Finish" if i==5 else "Next",f"advance-{i}")
 time.sleep(.8)
 dismiss_notes()
 assert label(hierarchy(capture(tag+"-finished")),"Start tour") is None,"Offer persists after finish"
finally:
 if record:
  try:sh("pkill","-INT","screenrecord")
  except sp.CalledProcessError:pass
  record.wait(timeout=20)
  adb("pull","/sdcard/ward-guided-tour.mp4",str(root/(tag+"-walkthrough.mp4")))
# Reopen and verify once. User can replay from settings without real data.
launch()
assert label(hierarchy(capture(tag+"-once")),"Start tour") is None,"Tour offer repeated after finish"
# Create only a synthetic QA program in this disposable emulator.
def scroll_to(text,suffix,partial=False):
 for i in range(16):
  p=capture(tag+f"-{suffix}-{i}");tree=hierarchy(p);el=label(tree,text,partial)
  if el is not None and rect(el)[1]>=48 and rect(el)[3]>rect(el)[1]+8 and rect(el)[3]<=Image.open(p).height-85:return el
  scroll()
 raise AssertionError("Cannot find "+text)
click_box(rect(scroll_to("Sacrament Meeting","create-practice-record")))
# Scroll until the actual editable field is fully visible, not merely
# its partially visible form label or an offscreen accessibility node.
input_node=None
for i in range(18):
 p=capture(tag+f"-attendance-input-visible-{i}");tree=hierarchy(p)
 image=Image.open(p)
 for n in tree.iter("node"):
  if n.get("class")!="android.widget.EditText":continue
  if "Not recorded" not in (n.get("text") or "") and "Attendance" not in (n.get("content-desc") or ""):continue
  x,y,x2,y2=rect(n)
  if y>=48 and y2<=image.height-85 and y2-y>=60 and x2-x>=100:input_node=n;break
 if input_node is not None:break
 scroll()
assert input_node is not None,"Visible attendance input unavailable"
click_box(rect(input_node));time.sleep(.7)
# Landscape keyboards may use full-screen editor; Android handles input.
sh("input","text","17");time.sleep(.7)
ime=sh("dumpsys","input_method")
if re.search(r"(?:mInputShown|mShowRequested)=true",ime):sh("input","keyevent","4");time.sleep(.6)
# Prove actual visible saved value; scroll only if keyboard shifted viewport.
for i in range(4):
 p=capture(tag+f"-qa-headcount-{i}");tree=hierarchy(p)
 if label(tree,"17") is not None:break
 scroll()
else:raise AssertionError("QA attendance 17 not visible after typing")
for _ in range(8):scroll(False)
tap_visible("Back","leave-qa-program")
tap_visible("Navigation menu","menu",True);tap_visible("Settings","settings")
for i in range(10):
 p=capture(tag+f"-replay-scroll-{i}");tree=hierarchy(p);el=label(tree,"Replay guided tour")
 if el is not None and rect(el)[1]>=48 and rect(el)[3]>rect(el)[1]+8 and rect(el)[3]<=Image.open(p).height-85:click_box(rect(el));break
 scroll()
else:raise AssertionError("Replay not found in Settings")
step(0);guide_tap("Skip","replay-skip")
assert label(hierarchy(capture(tag+"-replay-return")),"Replay guided tour") is not None,"Replay did not restore Settings"
for _ in range(8):scroll(False)
tap_visible("Navigation menu","retention-menu",True);tap_visible("Programs","retention-programs")
# Actual saved count is shown on the program card; no practice records should appear.
retained=scroll_to("Attendance: 17","retained-qa-count",True)
assert retained is not None
assert label(hierarchy(capture(tag+"-retained")),"Practice meeting",True) is None,"Practice example leaked into real programs"
# Fresh launch: explicitly skip, then verify no repeat after restart.
fresh_prepare(reduced=True);fresh_launch();capture(tag+"-reduced-motion-welcome");tap_visible("Skip for now","first-skip");dismiss_notes();launch()
assert label(hierarchy(capture(tag+"-skip-persisted")),"Start tour") is None,"Skip did not persist"
print("PASS native standalone welcome, start/finish/back, replay, reduced-motion fresh skip and persistence",flush=True)
