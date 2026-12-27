"""Screenshot-driven Android Conduct audit. No guessed taps, no production data."""
import os, subprocess as sp,time,re,xml.etree.ElementTree as ET,ast,base64,io,csv,json
from pathlib import Path
import cv2,numpy as np
from PIL import Image
phase="toolbar";W=390;H=844
root=Path("screens");root.mkdir(exist_ok=True)
pkg="com.angelocaringal.wardplanner.nativepreview"
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT,timeout=45)
def sh(*args):return adb("shell",*args).decode()
legacy=Path("qa/final-v024-controls.py").read_text()
templates=ast.literal_eval(re.search(r"^templates=(\{.*\})$",legacy,re.M).group(1))
def capture(name):
 time.sleep(.45);p=root/(name+".png");p.write_bytes(adb("exec-out","screencap","-p"));return p
def ocr_tree(p):
 raw=sp.check_output(["tesseract",str(p),"stdout","--psm","11","tsv"],stderr=sp.DEVNULL,timeout=25).decode()
 gray=Image.open(p).convert("L");import PIL.ImageOps as ops
 if np.asarray(gray).mean()<120:
  q=p.with_name(p.stem+"-inverted.png");ops.invert(gray).save(q)
  other=sp.check_output(["tesseract",str(q),"stdout","--psm","11","tsv"],stderr=sp.DEVNULL,timeout=25).decode();raw+="\n"+"\n".join(other.splitlines()[1:])
 p.with_suffix(".tsv").write_text(raw);tree=ET.Element("hierarchy");groups={}
 def add(text,coords,conf):
  x,y,x2,y2=coords;ET.SubElement(tree,"node",{"text":text,"bounds":f"[{x},{y}][{x2},{y2}]","confidence":str(conf)})
 for row in csv.DictReader(io.StringIO(raw),delimiter="\t"):
  txt=(row.get("text") or "").strip();conf=float(row.get("conf") or -1)
  if row.get("level")!="5" or conf<36 or not txt:continue
  x,y,w,h=map(int,[row[k] for k in ("left","top","width","height")]);coords=(x,y,x+w,y+h);add(txt,coords,conf)
  groups.setdefault(tuple(row[k] for k in ("page_num","block_num","par_num","line_num")),[]).append((txt,coords,conf))
 for line in groups.values():
  if len(line)>1:add(" ".join(x[0] for x in line),(min(x[1][0] for x in line),min(x[1][1] for x in line),max(x[1][2] for x in line),max(x[1][3] for x in line)),min(x[2] for x in line))
 p.with_suffix(".ocr.xml").write_text(ET.tostring(tree,encoding="unicode"));return tree
def hierarchy(p):
 sh("rm","-f","/data/local/tmp/ward-share-ui.xml")
 try:
  result=sp.check_output(["adb","shell","uiautomator","dump","/data/local/tmp/ward-share-ui.xml"],stderr=sp.STDOUT,timeout=12).decode()
  if "dumped to" not in result.lower():raise AssertionError(result)
  raw=sh("cat","/data/local/tmp/ward-share-ui.xml");p.with_suffix(".xml").write_text(raw);return ET.fromstring(raw)
 except (sp.TimeoutExpired,sp.CalledProcessError,ET.ParseError,AssertionError):
  return ocr_tree(p)
def label(tree,text,partial=False):
 q=text.casefold().replace("’","'")
 for n in tree.iter("node"):
  for v in (n.get("text") or "",n.get("content-desc") or ""):
   v=v.casefold().replace("’","'").strip()
   if v and (q in v if partial else q==v):return n
def rect(n):return tuple(map(int,re.findall(r"\d+",n.get("bounds"))))
def click_box(b):
 x,y,x2,y2=b;sh("input","tap",str((x+x2)//2),str((y+y2)//2));time.sleep(.7)
def scroll(forward=True):
 a,b=int(H*1.60),int(H*.54)
 if not forward:a,b=b,a
 sh("input","swipe",str(W),str(a),str(W),str(b),"350")
def tap(text,name,*,dynamic=False,scrollable=True,partial=False):
 for i in range(8):
  p=capture(name+f"-{i}");t=ocr_tree(p) if dynamic else hierarchy(p)
  el=label(t,text,partial)
  if el is not None:click_box(rect(el));return
  if label(t,"Quickstep isn't responding",True) is not None:
   close=label(t,"Close app");assert close is not None;click_box(rect(close));sh("am","start","-W","-n",pkg+"/.MainActivity");continue
  if scrollable and i>0:scroll()
  else:time.sleep(.6)
 raise AssertionError("Cannot observe actual "+text)
def icon(name,state,do_click=True):
 # Exact approved glyph crops from prior Android device proof; match against
 # fresh screenshot, across top 50%; no fixed coordinate taps.
 for i in range(3):
  p=capture(state+f"-{i}");rgb=cv2.imread(str(p));height,width=rgb.shape[:2]
  ref=cv2.imdecode(np.frombuffer(base64.b64decode(templates[name]),dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
  # In both modes use the actual pixel foreground, not fixed dark/light assumptions.
  ref=(ref<180).astype(np.uint8)*255
  area=cv2.cvtColor(rgb[:int(height*.82)],cv2.COLOR_BGR2GRAY)
  best=(-1,None)
  for dark in (False,True):
   mask=(area>180 if dark else area<180).astype(np.uint8)*255
   for scale in (.90,1,1.10):
    templ=cv2.resize(ref,None,fx=scale,fy=scale,interpolation=cv2.INTER_NEAREST)
    res=cv2.matchTemplate(mask,templ,cv2.TM_CCOEFF_NORMED);_,score,_,loc=cv2.minMaxLoc(res)
    if score>best[0]:best=score,(loc[0],loc[1],loc[0]+templ.shape[1],loc[1]+templ.shape[0])
  if best[0]>=.64:
   print("Observed actual glyph",name,best,flush=True)
   if do_click:click_box(best[1])
   return best[1]
  scroll(False)
 raise AssertionError("Could not identify actual "+name+" glyph on fresh screenshot")
def dark_edges(p):
 im=Image.open(p).convert("RGB");w,h=im.size
 bands={"left":im.crop((2,int(h*.09),10,int(h*.9))),"right":im.crop((w-10,int(h*.09),w-2,int(h*.9))),"top":im.crop((15,5,w-15,12)),"bottom":im.crop((15,h-12,w-15,h-5))}
 return {n:round(sum(1 for rgb in crop.getdata() if min(rgb)>205)/max(1,crop.width*crop.height),4) for n,crop in bands.items()}
def white_component(p,text):
 tree=ocr_tree(p);el=label(tree,text,True)
 if el is None:return None
 bx,by,bx2,by2=rect(el);cx=(bx+bx2)//2;cy=(by+by2)//2
 img=cv2.imread(str(p));mask=(img.min(axis=2)>205).astype(np.uint8)*255
 n,labels,stats,centers=cv2.connectedComponentsWithStats(mask)
 candidates=[]
 for x,y,w,h,area in stats[1:]:
  if x<=cx<=x+w and y<=cy<=y+h and 60<=w<=img.shape[1] and 38<=h<=210 and area>=2000:candidates.append((area,(int(x),int(y),int(x+w),int(y+h))))
 return max(candidates)[1] if candidates else None
def backing_visible(p):
 im=cv2.imread(str(p));h,w=im.shape[:2];mask=((im[:,:,2]>=245)&(im[:,:,1]>=240)&(im[:,:,0]>=225)).astype(np.uint8)*255
 n,l,stats,c=cv2.connectedComponentsWithStats(mask)
 # Actual 76x108dp image on ivory backing with 8dp margin; at 2x.
 return any(145<=bw<=215 and 205<=bh<=285 and area>=6500 and abs((x+bw/2)-w/2)<w*.12 for x,y,bw,bh,area in stats[1:])

# Static route entry from the already verified share smoke; timer screens are
# observed via screenshots, not stale accessibility hierarchy.
static_source=Path("qa/share-link-device.py").read_text().split("# Test-only clean emulator")[0]
namespace={"__name__":"toolbar_static"}
exec(compile(static_source,"qa/share-link-device.py","exec"),namespace)
def start(apk,width,height,scale=1):
 global W,H
 W,H=width,height
 adb("install","-r",apk);sh("pm","clear",pkg)
 sh("wm","size",f"{W*2}x{H*2}");sh("wm","density","320");sh("settings","put","system","font_scale",str(scale))
 sh("settings","put","system","screen_off_timeout","2147483647")
 # Dismiss only the emulator's educational immersive-mode help in this
 # disposable test device. This is not permission or security bypass.
 sh("settings","put","secure","immersive_mode_confirmations","confirmed")
 sh("svc","wifi","disable");sh("svc","data","disable");sh("cmd","connectivity","airplane-mode","enable")
 namespace["W"]=W;namespace["H"]=H
 # A fresh runner sometimes returns to Quickstep launcher after "Status: ok".
 # Observe actual visible app state and re-launch only the test app, bounded.
 ready=False
 for attempt in range(5):
  print(sh("am","start","-W","-n",pkg+"/.MainActivity"),flush=True);time.sleep(4)
  name=f"startup-{width}-{scale}-{attempt}"
  try:tree=namespace["snap"](name)
  except AssertionError:continue
  ls=namespace["labels"](tree)
  if any("Quickstep isn't responding" in x for x in ls):
   close=namespace["find"](tree,"Close app")
   if close is not None:namespace["click"](close);time.sleep(1)
   continue
  if any("keeps stopping" in x or "isn't responding" in x for x in ls):raise AssertionError("Unexpected crash "+str(ls))
  got=namespace["find"](tree,"Got it")
  if got is not None:namespace["click"](got);ready=True;break
  if namespace["find"](tree,"Sacrament Meeting") is not None:ready=True;break
  print("App not visible yet; bounded relaunch",ls,flush=True)
  sh("am","force-stop",pkg)
 assert ready,"Android test app not visible after bounded startup retries"
 namespace["tap"]("Sacrament Meeting",f"new-{width}-{scale}")
 namespace["tap"]("Conduct",f"conduct-{width}-{scale}")
 time.sleep(1)
def cy(rect):return (rect[1]+rect[3])/2
def measurement(tag,wide):
 p=capture(tag);tree=ocr_tree(p);edit=label(tree,"Edit")
 assert edit is not None,"Edit label not observed in fresh screenshot"
 edit=rect(edit)
 full=icon("fullscreen",tag+"-fullscreen",False)
 moon=icon("moon",tag+"-moon",False)
 result={"viewportDp":W,"fontScale":sh("settings","get","system","font_scale").strip(),"edit":edit,"fullscreen":full,"moon":moon,"verticalDifferenceDp":round(abs(cy(full)-cy(edit))/2,2)}
 print("TOOLBAR EVIDENCE",json.dumps(result),flush=True)
 if wide=="before":assert result["verticalDifferenceDp"]>30,"Prior fullscreen unexpectedly already aligned"
 else:assert result["verticalDifferenceDp"]<=26,"Fullscreen not aligned with Edit"
 return result

def countdown_read(p):
 t=ocr_tree(p);label_el=label(t,"Remaining",True)
 assert label_el is not None,"Remaining label not visible on actual screenshot"
 y=rect(label_el)[1];candidates=[]
 for node in t.iter("node"):
  value=(node.get("text") or "").strip()
  if re.fullmatch(r"\d{2}:\d{2}:\d{2}",value):
   b=rect(node)
   if b[1]>=y:candidates.append((b[3]-b[1],value,b))
 assert candidates,"Actual countdown digits not detected"
 _,value,b=max(candidates)
 secs=sum(int(v)*60**(2-i) for i,v in enumerate(value.split(":")))
 end=label(t,"Ends at",True)
 assert end is not None,"Actual end-time label missing"
 reset=label(t,"Reset")
 assert reset is not None,"Reset control missing"
 assert rect(reset)[1]<b[1],"Reset not above countdown"
 # Determine the hourglass crop from the actual observed digit position and
 # local color mask (warm sand), avoiding a guessed input coordinate.
 rgb=np.array(Image.open(p).convert("RGB"));height,width=rgb.shape[:2]
 mask=(rgb[:,:,0]>110)&(rgb[:,:,0]>rgb[:,:,1]*1.12)&(rgb[:,:,1]>rgb[:,:,2]*1.15)
 roi=mask[max(0,y-25):min(height,b[3]+45),:b[0]]
 Y,X=np.where(roi)
 assert len(X)>20,"Warm hourglass pixels not visible"
 x1,x2=int(X.min()),int(X.max()+1);y1,y2=int(Y.min()+max(0,y-25)),int(Y.max()+1+max(0,y-25))
 return {"secs":secs,"digits":value,"digitsBounds":b,"end":end.get("text"),"resetBounds":rect(reset),"hourglassBounds":[x1,y1,x2,y2]}

def pick_open(current,tag):
 tap(current,tag+"-trigger",dynamic=True,scrollable=False)
 return capture(tag)
def cancel(tag):
 tap("Cancel",tag,dynamic=True,scrollable=False)
def modal_check(path):
 t=ocr_tree(path)
 for name in ("English","Tagalog","Cebuano","Cancel"):
  assert label(t,name) is not None,"Missing language dialog option "+name
 for node in t.iter("node"):
  txt=node.get("text","").lower()
  assert not re.search(r"english\s*tagalog\s*cebuano",txt),"Concatenated modal title remains"
def boxes(path,dark=False):
 t=ocr_tree(path);reset=label(t,"Reset")
 assert reset is not None,"Reset not found in fresh screenshot"
 bx,by,bx2,by2=rect(reset);cy=(by+by2)//2
 image=np.array(Image.open(path).convert("RGB"))
 rgb=np.array((42,65,84) if dark else (237,243,247))
 mask=(np.max(np.abs(image.astype(np.int16)-rgb),axis=2)<=2).astype(np.uint8)*255
 _,_,stats,_=cv2.connectedComponentsWithStats(mask)
 cells=[]
 for x,y,w,h,area in stats[1:]:
  if y<=cy<=y+h and w>=75 and h>=60 and area>=3000:
   cells.append([int(x),int(y),int(w),int(h)])
 cells.sort(key=lambda c:c[0])
 assert len(cells)==2,"Two matching clock/Reset pills not visually confirmed: "+str(cells)
 assert abs(cells[0][3]-cells[1][3])<=3,"Clock and Reset heights not equal: "+str(cells)
 print("CLOCK BOX EVIDENCE",path.name,cells,flush=True)
 return cells
results={}
# Exact published baseline, no real program records.
start("before/Ward-Planner-React-Native.apk",390,844)
capture("before-390-clock")
before=pick_open("English","before-390-language")
cancel("before-390-cancel")
# Final signed candidate at normal mobile width.
start("out/Ward-Planner-React-Native.apk",390,844)
p=capture("after-390-clock-light");results["390-light"]=boxes(p)
a=countdown_read(p);time.sleep(2);b=countdown_read(capture("after-390-tick"));assert b["secs"]<a["secs"] and a["end"]==b["end"]
p=pick_open("English","after-390-language-light");modal_check(p);cancel("after-390-cancel")
p=pick_open("English","after-390-language-reopen");modal_check(p)
tap("Tagalog","after-select-tagalog",dynamic=True,scrollable=False)
p=pick_open("Tagalog","after-390-language-tagalog");modal_check(p)
tap("Cebuano","after-select-cebuano",dynamic=True,scrollable=False)
p=pick_open("Cebuano","after-390-language-cebuano");modal_check(p)
tap("English","after-select-english",dynamic=True,scrollable=False)
p=capture("after-390-back-english");c=countdown_read(p)
click_box(c["resetBounds"]);d=countdown_read(capture("after-390-reset"));assert 3595<=d["secs"]<=3600
icon("moon","after-390-night-toggle")
p=capture("after-390-clock-dark");results["390-dark"]=boxes(p,True)
p=pick_open("English","after-390-language-dark");modal_check(p);cancel("after-390-dark-cancel")
icon("fullscreen","after-390-fullscreen-toggle")
p=capture("after-390-fullscreen")
for i in range(4):
 t=ocr_tree(p);it=label(t,"Got it",True)
 if it is not None:click_box(rect(it));p=capture("after-390-fullscreen-dialog-dismissed")
 else:time.sleep(.6);p=capture("after-390-fullscreen-check-"+str(i))
p=capture("after-390-fullscreen-final");assert max(dark_edges(p).values())<.08
# Small/large-text and tablet visual evidence, in both appearances.
for width,height,scale in ((320,740,1.3),(768,1024,1)):
 start("out/Ward-Planner-React-Native.apk",width,height,scale)
 p=capture(f"after-{width}-clock-light");results[f"{width}-light"]=boxes(p)
 p=pick_open("English",f"after-{width}-language-light");modal_check(p);cancel(f"after-{width}-cancel-light")
 icon("moon",f"after-{width}-night-toggle")
 p=capture(f"after-{width}-clock-dark");results[f"{width}-dark"]=boxes(p,True)
 p=pick_open("English",f"after-{width}-language-dark");modal_check(p);cancel(f"after-{width}-cancel-dark")
(root/"picker-clock-measurements.json").write_text(json.dumps(results,indent=2))
print("PASS actual Android old/new picker, all three language selections, cancel, timer/Reset, matching clock/Reset box heights, dark fullscreen, 320/390/768 light and dark screenshots",flush=True)
