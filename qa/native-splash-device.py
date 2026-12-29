"""Real signed APK cold/warm splash recording, no simulated screen or timing padding."""
import os,subprocess,time,xml.etree.ElementTree as ET,re,json,pathlib,hashlib
import numpy as np
from PIL import Image
PKG="com.angelocaringal.wardplanner.nativepreview"
ACT=PKG+"/.MainActivity"
W=int(os.environ["SPLASH_WIDTH"]);H=int(os.environ["SPLASH_HEIGHT"])
OUT=pathlib.Path("screens");OUT.mkdir(exist_ok=True)
APK="out/Ward-Planner-React-Native.apk"
def adb(*args,check=True):
 return subprocess.run(["adb",*map(str,args)],check=check,capture_output=True,text=True).stdout
def shell(*args,check=True):return adb("shell",*args,check=check)
def ui():
 shell("uiautomator","dump","/sdcard/ward-ui.xml")
 return ET.fromstring(shell("cat","/sdcard/ward-ui.xml"))
def matching(root,name):
 return [n for n in root.iter("node") if name in (n.get("text"),n.get("content-desc"),n.get("resource-id"))]
def wait_node(name,timeout=30):
 until=time.monotonic()+timeout
 while time.monotonic()<until:
  try:
   nodes=matching(ui(),name)
   if nodes:return nodes[0]
  except Exception:pass
  time.sleep(.4)
 raise AssertionError("Missing actual UI: "+name)
def tap(node):
 m=re.findall(r"\d+",node.get("bounds",""));x,y,X,Y=map(int,m);shell("input","tap",int((x+X)/2),int((y+Y)/2));time.sleep(.6)
def dismiss_onboarding():
 until=time.monotonic()+40
 while time.monotonic()<until:
  root=ui();labels=[n.get("text") or n.get("content-desc") for n in root.iter("node")]
  for key in ["Skip for now","Got it","Close"]:
   candidates=matching(root,key)
   if candidates and (key!="Close" or "What's new" in labels or "You’re using the new version" in labels or "You're using the new version" in labels):
    tap(candidates[0]);break
  else:
   if matching(root,"ward-bottom-home"):return
  time.sleep(.4)
 raise AssertionError("Home not reached after genuine welcome/notes")
def record(tag,cold):
 if cold:
  shell("am","force-stop",PKG);shell("input","keyevent","3");time.sleep(1.6)
 else:shell("input","keyevent","3");time.sleep(.7)
 shell("rm","-f","/sdcard/ward-splash.mp4")
 # Record at 1 pixel/dp to make actual physical sizing objectively measurable.
 rec=subprocess.Popen(["adb","shell","screenrecord","--size",f"{W}x{H}","--bit-rate","3500000","--time-limit","10","/sdcard/ward-splash.mp4"],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 time.sleep(2.2)
 shell("am","start","-W","-a","android.intent.action.MAIN","-c","android.intent.category.LAUNCHER","-n",ACT)
 _,err=rec.communicate(timeout=24)
 assert rec.returncode==0,err.decode(errors="replace")
 target=OUT/(tag+".mp4");adb("pull","/sdcard/ward-splash.mp4",target)
 assert target.stat().st_size>10000,target
 return target
def analyze(tag,video,cold):
 folder=OUT/(tag+"-frames");folder.mkdir(exist_ok=True)
 subprocess.run(["ffmpeg","-v","error","-i",str(video),"-vf","fps=24",str(folder/"%04d.png")],check=True)
 files=sorted(folder.glob("*.png"));assert files
 splash=[];blank=[];measure=[]
 for i,f in enumerate(files):
  rgb=np.asarray(Image.open(f).convert("RGB"),dtype=np.int16);h,w=rgb.shape[:2]
  # Ignore system status/navigation bars and launcher animation outside the
  # main window. A fully rendered splash must be navy-dominant with a single
  # centered gold mark near the approved 132dp visible width.
  inner=rgb[int(h*.07):int(h*.93),int(w*.025):int(w*.975)]
  navy=np.max(abs(inner-np.array([21,54,80])),axis=-1)<=12
  white=(inner.min(axis=-1)>232)
  gold=(rgb[:,:,0]>207)&(rgb[:,:,1]>158)&(rgb[:,:,1]<237)&(rgb[:,:,2]>95)&(rgb[:,:,2]<190)&(rgb[:,:,0]-rgb[:,:,2]>65)
  ys,xs=np.nonzero(gold)
  if navy.mean()>.88 and len(xs)>70:
   x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
   wd=(x1-x0+1)*W/w;ht=(y1-y0+1)*H/h;cx=(x0+x1)/2/w;cy=(y0+y1)/2/h
   # Welcome UI contains text/controls not part of the splash and must not be
   # classified as splash. Use overall gold bounds and central location.
   if 80<=wd<=158 and 74<=ht<=158 and abs(cx-.5)<.035 and abs(cy-.5)<.055:
    splash.append(i);measure.append({"widthDp":float(wd),"heightDp":float(ht),"centerX":float(cx),"centerY":float(cy),"navyFraction":float(navy.mean())})
  if white.mean()>.985:blank.append(i)
 if cold:
  assert splash, f"{tag}: native/boot navy logo frame not captured; inspect actual video"
  # White flash between the splash sequence and fully painted content. The
  # launcher prior to the splash is excluded; normal UI has text/cards.
  last=max(splash);first=min(splash)
  flashes=[i for i in blank if first<=i<=min(len(files)-1,last+24)]
  assert not flashes, f"{tag}: white flash after first launch splash, frames {flashes}"
  import shutil
  shutil.copyfile(files[splash[len(splash)//2]],OUT/(tag+"-splash.png"))
  print(f"PASS {tag}: real splash, {len(splash)} captured frames, {measure[len(measure)//2]}")
 else:
  assert not splash, f"{tag}: splash appeared on warm resume"
  print(f"PASS {tag}: no splash repeated on warm resume")
 # Representative frame and diagnostics retained; large individual frame
 # archives are unnecessary because the full MP4 is retained.
 import shutil
 shutil.rmtree(folder)
 return {"tag":tag,"frames":len(files),"splashFrames":len(splash),"whiteFrames":blank,"measure":measure}
adb("install","-r",APK)
shell("pm","clear",PKG)
shell("wm","size",f"{W*2}x{H*2}");shell("wm","density","320");shell("settings","put","system","font_scale","1.0")
shell("input","keyevent","4",check=False);shell("input","keyevent","3");time.sleep(.8)
shell("cmd","uimode","night","no")
proof=[]
# First-ever fresh start explicitly exercises existing welcome/tour offer.
proof.append(analyze("fresh-light",record("fresh-light",True),True))
wait_node("ward-welcome-skip")
dismiss_onboarding()
wait_node("ward-bottom-home")
proof.append(analyze("existing-light",record("existing-light",True),True))
wait_node("ward-bottom-home")
shell("cmd","uimode","night","yes");time.sleep(2)
proof.append(analyze("existing-dark",record("existing-dark",True),True))
wait_node("ward-bottom-home")
pid=shell("pidof",PKG).strip();assert pid
proof.append(analyze("warm-dark",record("warm-dark",False),False))
assert shell("pidof",PKG).strip()==pid,"Activity did not resume in same live app process"
wait_node("ward-bottom-home")
(OUT/"splash-proof.json").write_text(json.dumps({"api":shell("getprop","ro.build.version.sdk").strip(),"widthDp":W,"heightDp":H,"apkSha256":hashlib.sha256(open(APK,"rb").read()).hexdigest(),"runs":proof},indent=2))
print("PASS actual fresh/return light, cold dark and warm resume; welcome and dashboard retained.")
