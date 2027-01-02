"""Verify the actual Android Share dialog on a synthetic clean emulator."""
import re, subprocess as sp, time, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

pkg="com.angelocaringal.wardplanner.nativepreview"
out=Path("share-dark-evidence");out.mkdir(exist_ok=True)
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT,timeout=50)
def sh(*args):return adb("shell",*args).decode()
def snapshot(name):
 for attempt in range(5):
  time.sleep(.7)
  try:
   sh("rm","-f","/data/local/tmp/ward-share.xml")
   sh("uiautomator","dump","/data/local/tmp/ward-share.xml")
   xml=sh("cat","/data/local/tmp/ward-share.xml")
   tree=ET.fromstring(xml)
   (out/(name+".xml")).write_text(xml)
   (out/(name+".png")).write_bytes(adb("exec-out","screencap","-p"))
   return tree
  except (sp.SubprocessError,ET.ParseError):
   time.sleep(1)
 raise AssertionError("Cannot read Android UI hierarchy: "+name)
def find(tree,label):
 ns=list(tree.iter("node"))
 found=next((n for n in ns if n.get("content-desc")==label or (n.get("resource-id") or "").split("/")[-1]==label),None)
 return found if found is not None else next((n for n in ns if n.get("text")==label),None)
def box(n):return tuple(map(int,re.findall(r"\d+",n.get("bounds",""))))
def tap_node(n):
 x,y,X,Y=box(n);sh("input","tap",str((x+X)//2),str((y+Y)//2))
def tap(label,name):
 for i in range(12):
  tree=snapshot(name)
  n=find(tree,label)
  if n is not None:
   tap_node(n);time.sleep(1);return
  ls=[v for n in tree.iter("node") for v in (n.get("text"),n.get("content-desc")) if v]
  if any("what's new" in v.casefold() for v in ls):
   close=find(tree,"Close")
   if close is None:raise AssertionError("What's new dialog has no Close control")
   tap_node(close);time.sleep(1);continue
  if "Skip for now" in ls:tap_node(find(tree,"Skip for now"));continue
  if "Got it" in ls:tap_node(find(tree,"Got it"));continue
  sh("input","swipe","360","1250","360","450","400")
 raise AssertionError("Missing "+label+": "+str(ls))
sh("wm","size","720x1600");sh("wm","density","320")
sh("cmd","uimode","night","yes")
adb("install","-r","out/Ward-Planner-React-Native.apk")
sh("pm","clear",pkg)
sh("am","start","-W","-n",pkg+"/.MainActivity")
time.sleep(4)
tap("Sacrament Meeting","home")
tap("Preview","editor")
tap("Share","preview")
tap("Conductor’s script","share-program")
tree=snapshot("share-dark")
picker=find(tree,"ward-share-language")
if picker is None:picker=find(tree,"English")
program=find(tree,"Program");script=find(tree,"Conductor’s script")
assert picker is not None and program is not None and script is not None,"Missing Share controls"
px,py,pX,pY=box(picker);ax,ay,aX,aY=box(program);bx,by,bX,bY=box(script)
assert px-12<=ax and abs(pX-bX)<=12 and aX<bx and abs(ay-by)<=12, ("Tabs do not fill the selector width",box(picker),box(program),box(script))
assert bX-bx>aX-ax, "Conductor tab should use more of the row"
im=Image.open(out/"share-dark.png").convert("RGB")
# Look for the light outline at the vertical midpoint of the selector's left edge.
edge=[im.getpixel((x,(py+pY)//2)) for x in range(px,min(px+7,im.width))]
assert any(max(abs(c-v) for c,v in zip(rgb,(133,160,182)))<28 for rgb in edge),("Dark border not visible",edge)
tap_node(picker)
tree=snapshot("language-dark")
assert find(tree,"Tagalog") is not None,"Language menu did not open"
tap_node(find(tree,"Tagalog"));time.sleep(1)
assert find(snapshot("share-tagalog"),"Tagalog") is not None
print("PASS actual dark Share outline, full-width tabs and language selection",flush=True)
