"""Actual Android emulator screenshots. No external share/production storage writes."""
import os, subprocess as sp,time,re,xml.etree.ElementTree as ET
from pathlib import Path
phase=os.environ.get("SHARE_PHASE","after")
from PIL import Image
import json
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
def box(n):return list(map(int,re.findall(r"\d+",n.get("bounds"))))
def dark_edges(file):
 im=Image.open(root/(file+".png")).convert("RGB");w,h=im.size
 bands={"left":im.crop((2,int(h*.09),10,int(h*.9))),"right":im.crop((w-10,int(h*.09),w-2,int(h*.9))),"top":im.crop((15,5,w-15,12)),"bottom":im.crop((15,h-12,w-15,h-5))}
 return {name:round(sum(1 for rgb in crop.getdata() if min(rgb)>205)/max(1,crop.width*crop.height),4) for name,crop in bands.items()}
def control_edges(tree):
 sections=find(tree,"Sections");assert sections is not None,"Missing Sections"
 picker=next((n for n in tree.iter("node") if "ward-live-language" in (n.get("resource-id") or "")),None)
 if picker is None:picker=next((n for n in tree.iter("node") if "Spinner" in (n.get("class") or "")),None)
 assert picker is not None,"Language picker bounds unavailable: "+str(labels(tree))
 return {"sections":box(sections),"language":box(picker)}
adb("install","-r","out/Ward-Planner-React-Native.apk");sh("pm","clear",pkg)
sh("wm","size",f"{W*2}x{H*2}");sh("wm","density","320")
sh("settings","put","system","font_scale",os.environ.get("AUDIT_SCALE","1.0"));sh("settings","put","system","screen_off_timeout","2147483647")
sh("svc","wifi","disable");sh("svc","data","disable");sh("cmd","connectivity","airplane-mode","enable")
print(sh("am","start","-W","-n",pkg+"/.MainActivity"),flush=True);time.sleep(5)
tap("Got it","advisory",start=True);tap("Sacrament Meeting","synthetic-create");tap("Conduct","conduct")
tap("moon","night-toggle",scroll=False);tap("maximize","fullscreen-toggle",scroll=False)
tap("Agenda","dark-agenda",scroll=False);agenda=snap(phase+"-dark-agenda-logo")
if phase=="after":
 backing=next((n for n in agenda.iter("node") if "ward-dark-logo-backing" in (n.get("resource-id") or "")),None)
 logo=find(agenda,"Church symbol")
 assert backing is not None or logo is not None,"Dark logo backing/image missing: "+str(labels(agenda))
tap("Script","return-script",scroll=False)
tap("Teleprompter","open-prompter")
tree=snap(phase+"-fullscreen-night")
white=dark_edges(phase+"-fullscreen-night");edges=control_edges(tree)
result={"phase":phase,"width":W,"height":H,"darkEdgeWhiteFractions":white,"controlBounds":edges,"rightEdgeDifference":abs(edges["sections"][2]-edges["language"][2])}
print("FULLSCREEN EVIDENCE",json.dumps(result),flush=True)
if phase=="after":
 assert max(white.values())<.08,"Outer white gutter in fullscreen: "+str(white)
 assert result["rightEdgeDifference"]<=8,"Sections right edge drift: "+str(edges)
 # The user can scroll, stop, return to sections and exit fullscreen.
 tap("Scroll","prompter-start",scroll=False);time.sleep(1.4)
 # Pause can be observed via native hierarchy; never guess a tap.
 tap("Pause","prompter-pause",scroll=False);snap("after-scroll-paused")
 tap("Sections","prompter-sections",scroll=False);assert find(snap("after-sections"),"Teleprompter") is not None
 tap("moon","light-toggle",scroll=False)
 tap("Agenda","light-agenda",scroll=False);light=snap("after-light-agenda-logo")
 assert not any("ward-dark-logo-backing" in (n.get("resource-id") or "") for n in light.iter("node"))
 tap("Script","light-return-script",scroll=False)
 tap("Teleprompter","light-prompter")
 tree=snap("after-fullscreen-light");assert find(tree,"Sections") is not None
 tap("Sections","light-sections",scroll=False);tap("maximize","exit-fullscreen",scroll=False)
 assert find(snap("after-fullscreen-exit"),"Teleprompter") is not None
 print("PASS fullscreen dark edges, control alignment, scroll/pause, sections, light and fullscreen exit",flush=True)
(root/"result.json").write_text(json.dumps(result,indent=2))
