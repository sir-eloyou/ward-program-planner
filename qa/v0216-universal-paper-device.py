"""Actual native paper review on an isolated disposable Android emulator."""
import os,subprocess as sp,time,re,xml.etree.ElementTree as ET
from pathlib import Path
W=int(os.environ["QA_WIDTH"]);H=int(os.environ["QA_HEIGHT"]);root=Path("screens");root.mkdir(exist_ok=True)
pkg="com.angelocaringal.wardplanner.nativepreview"
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT,timeout=180 if args[0]=="install" else 50)
def sh(*args):return adb("shell",*args).decode()
def snap(name):
 time.sleep(.55)
 for i in range(3):
  try:
   sh("rm","-f","/data/local/tmp/paper-tree.xml")
   assert "dumped to" in sh("uiautomator","dump","/data/local/tmp/paper-tree.xml").lower()
   raw=sh("cat","/data/local/tmp/paper-tree.xml");tree=ET.fromstring(raw)
   (root/(name+".xml")).write_text(raw);(root/(name+".png")).write_bytes(adb("exec-out","screencap","-p"))
   return tree
  except (AssertionError,sp.CalledProcessError,sp.TimeoutExpired,ET.ParseError):time.sleep(.5)
 raise AssertionError("Fresh hierarchy unavailable "+name)
def rect(n):return tuple(map(int,re.findall(r"\d+",n.get("bounds",""))))
def visible(n):
 try:x,y,x2,y2=rect(n);return 0<=x<x2<=W*2 and 24<=y<y2<=H*2-24 and x2-x>7 and y2-y>7
 except:return False
def find(t,label,partial=False,resource=False,field=False):
 vals=("resource-id",) if resource else ("text","content-desc","hint")
 ns=[n for n in t.iter("node") if visible(n) and (not field or n.get("class")=="android.widget.EditText") and any((label.casefold() in (n.get(k)or"").casefold()) if partial else label.casefold()==(n.get(k)or"").casefold() for k in vals)]
 return next((n for n in ns if n.get("clickable")=="true"),ns[0] if ns else None)
def click(n):
 x,y,x2,y2=rect(n);sh("input","tap",str((x+x2)//2),str((y+y2)//2));time.sleep(.8)
def swipe(up=True):
 a,b=int(H*1.55),int(H*.55)
 if not up:a,b=b,a
 sh("input","swipe",str(int(W*.7)),str(a),str(int(W*.7)),str(b),"450");time.sleep(.25)
def tap(label,tag,partial=False,field=False,rounds=16):
 for i in range(rounds):
  t=snap(f"{tag}-{i}")
  if any(find(t,f"{launcher} isn't responding",True) is not None for launcher in ("Quickstep","Pixel Launcher")):
   c=find(t,"Close app");assert c is not None;click(c);sh("am","start","-W","-n",pkg+"/.MainActivity");continue
  node=find(t,label,partial,field=field)
  if node is not None:click(node);return
  if i<5:swipe(True)
  else:swipe(False)
 raise AssertionError("Missing "+label)
def seek(label,tag,partial=False):
 for i in range(12):
  t=snap(f"{tag}-{i}")
  if find(t,label,partial) is not None:return t
  swipe(True)
 raise AssertionError("Missing visible "+label)
def top():
 for _ in range(5):swipe(False)
for attempt in range(2):
 try:
  adb("install","-r","out/Ward-Planner-React-Native.apk");break
 except sp.TimeoutExpired:
  if attempt:raise
  sh("getprop","sys.boot_completed");time.sleep(10)
# Test data is solely synthetic and isolated in this disposable emulator.
sh("pm","clear",pkg);sh("wm","size",f"{W*2}x{H*2}");sh("wm","density","320")
sh("settings","put","system","font_scale","1.0");sh("settings","put","system","screen_off_timeout","2147483647")
sh("svc","wifi","disable");sh("svc","data","disable");sh("cmd","connectivity","airplane-mode","enable")
sh("am","start","-W","-n",pkg+"/.MainActivity");time.sleep(5)
for i in range(12):
 t=snap(f"launch-{i}")
 if any(find(t,f"{launcher} isn't responding",True) is not None for launcher in ("Quickstep","Pixel Launcher")):
  c=find(t,"Close app");assert c is not None;click(c);sh("am","start","-W","-n",pkg+"/.MainActivity");continue
 node=find(t,"Skip for now")
 if node is None:node=find(t,"Got it")
 if node is not None:click(node);continue
 if find(t,"What's new") is not None:
  node=find(t,"Close");assert node is not None;click(node);continue
 if find(t,"Ward Planner",True) is not None:break
 time.sleep(1)
tap("Sacrament Meeting","new-synthetic-program")
tap("Ward / Branch","ward",field=True);sh("input","text","Sample%sWard");sh("input","keyevent","4")
tap("Stake / District","stake",field=True);sh("input","text","Example%sStake");sh("input","keyevent","4")
top();tap("Preview","preview")
tap("Fullscreen handout","default-fullscreen",partial=True);snap("paper-default-A-wrapped");tap("Close","close-default");top();tap("Program design","open-design")
t=seek("Reverent Classic","default-header",True);assert find(t,"Reverent Classic",True) is not None
snap("paper-header-picker")
tap("Compact Program","compact-header");top();tap("Type","type-tab");snap("paper-typography-picker");tap("Modern Sans","choose-modern-sans");top();tap("Program design","close-compact-picker");tap("Fullscreen handout","compact-fullscreen",partial=True);snap("paper-compact-modern-sans-fit");tap("Close","close-compact");top();tap("Program design","open-program-first-picker");tap("Header","header-tab-new");tap("Program First","program-first-header");top();tap("Type","type-tab-second");tap("Editorial","choose-editorial");top();tap("Program design","close-editorial-picker");tap("Fullscreen handout","editorial-fullscreen",partial=True);snap("paper-program-first-editorial-fit");tap("Close","close-editorial");top();tap("Program design","open-final-picker");tap("Header","header-tab-classic");tap("Modern Ward","modern-header");top();tap("Type","type-tab-final");tap("Classic Serif","restore-classic-serif");top()
tap("Border","border-tab");snap("paper-border-picker")
tap("Chapel arch","select-border");top();tap("Icon","icon-tab");snap("paper-icon-picker")
tap("Chapel outline","select-icon");top();tap("Columns","columns-tab");snap("paper-columns-picker")
tap("Two columns","select-two-columns");top();tap("Program design","close-design")
tap("Fullscreen handout","open-fullscreen",partial=True);t=snap("paper-fullscreen-fit")
assert find(t,"Close") is not None or find(t,"Fit",True) is not None,"Fullscreen not visible"
tap("Close","close-fullscreen")
# One actual renderer shown for the approved synthetic project and no edits lost.
top();seek("The Church of Jesus Christ of Latter-day Saints","actual-paper-church",True)
snap("paper-actual-program")
print("PASS actual native phone/tablet compact picker, approved heading and alternate style, two-column selection plus fullscreen",flush=True)
