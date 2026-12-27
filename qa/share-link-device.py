"""Actual Android emulator screenshots. No external share/production storage writes."""
import os, subprocess as sp,time,re,xml.etree.ElementTree as ET
from pathlib import Path
phase=os.environ.get("SHARE_PHASE","after")
W=int(os.environ.get("AUDIT_WIDTH","390"));H=int(os.environ.get("AUDIT_HEIGHT","844"))
root=Path("screens");root.mkdir(exist_ok=True)
pkg='com.angelocaringal.wardplanner.nativepreview'
def adb(*args):return sp.check_output(["adb",*args],stderr=sp.STDOUT,timeout=45)
def sh(*args):return adb("shell",*args).decode()
def snap(name):
 time.sleep(.45)
 (root/(name+".png")).write_bytes(adb("exec-out","screencap","-p"))
 for i in range(3):
  sh("rm","-f","/data/local/tmp/share-tree.xml")
  try:
   result=sh("uiautomator","dump","/data/local/tmp/share-tree.xml")
   if "dumped to" not in result.lower():raise AssertionError(result)
   raw=sh("cat","/data/local/tmp/share-tree.xml");tree=ET.fromstring(raw)
   (root/(name+".xml")).write_text(raw)
   (root/(name+".png")).write_bytes(adb("exec-out","screencap","-p"))
   return tree
  except (sp.TimeoutExpired,sp.CalledProcessError,ET.ParseError,AssertionError) as e:
   print("Fresh hierarchy unavailable; retry",i,str(e),flush=True);time.sleep(.5)
 raise AssertionError("No fresh accessibility hierarchy; screenshot retained: "+name)
def labels(tree):return [v for n in tree.iter("node") for v in (n.get("text"),n.get("content-desc")) if v]
def find(t,label,partial=False):
 return next((n for n in t.iter("node") if any((label.casefold() in v.casefold() if partial else label.casefold()==v.strip().casefold()) for v in [n.get("text") or "",n.get("content-desc") or ""])),None)
def click(n):
 x,y,x2,y2=map(int,re.findall(r"\d+",n.get("bounds")));sh("input","tap",str((x+x2)//2),str((y+y2)//2))
def tap(label,name,partial=False,start=False,scroll=True):
 for i in range(10):
  tree=snap(name)
  ls=labels(tree)
  if any("Quickstep isn't responding" in s for s in ls):
   close=find(tree,"Close app");assert close is not None;click(close);time.sleep(2);sh("am","start","-W","-n",pkg+"/.MainActivity");continue
  assert not any("keeps stopping" in s or "isn't responding" in s for s in ls),str(ls)
  el=find(tree,label,partial)
  if el is not None:click(el);time.sleep(1.2);return
  if start:time.sleep(1.6)
  elif scroll:sh("input","swipe",str(W),str(int(H*1.55)),str(W),str(int(H*.52)),"350")
  else:time.sleep(.8)
 raise AssertionError(f"Missing {label}: {ls}")
# Test-only clean emulator, no real records or shared account.
adb("install","-r","out/Ward-Planner-React-Native.apk")
sh("pm","clear",pkg)
sh("wm","size",f"{W*2}x{H*2}");sh("wm","density","320")
sh("settings","put","system","font_scale",os.environ.get("AUDIT_SCALE","1.0"))
sh("settings","put","system","screen_off_timeout","2147483647")
# No production snapshot writes from emulator. Browser/crypto tests use isolated mocks.
sh("svc","wifi","disable");sh("svc","data","disable")
sh("cmd","connectivity","airplane-mode","enable")
print(sh("am","start","-W","-n",pkg+"/.MainActivity"),flush=True)
time.sleep(5)
tap("Got it","advisory",start=True)
tap("Sacrament Meeting","synthetic-create")
tap("Preview & print","preview")
tap("Share","open-share")
tree=snap(phase+"-share-top")
if phase=="before":
 assert find(tree,"Close") is not None
 if find(tree,"Copy link") is None:sh("input","swipe",str(W),str(int(H*1.55)),str(W),str(int(H*.52)),"350")
 snap(phase+"-share-actions")
else:
 assert find(tree,"Copy link") is not None,"Copy link must be visible first on standard mobile: "+str(labels(tree))
 snap("after-share-actions")
 tap("Copy link","after-copy-link",scroll=False)
 time.sleep(15)
 tree=snap("after-offline-notice")
 if find(tree,"Short link unavailable",True) is None:
  sh("input","swipe",str(W),str(int(H*1.55)),str(W),str(int(H*.52)),"350")
  tree=snap("after-offline-notice-lower")
 assert find(tree,"Short link unavailable",True) is not None,"Expected no silent long fallback "+str(labels(tree))
 tap("Copy offline link (long)","after-copy-explicit-offline")
 tree=snap("after-explicit-offline-copied")
 # Notice may be above the scroll viewport: capture after returning to top.
 if find(tree,"Long offline link copied",True) is None:
  sh("input","swipe",str(W),str(int(H*.50)),str(W),str(int(H*1.65)),"350")
  tree=snap("after-offline-copy-confirm")
 assert find(tree,"Long offline link copied",True) is not None,str(labels(tree))
 print("PASS actual Android offline share UI: Copy link visible, no silent long fallback, explicit copy status",flush=True)
