"""Exact native Appearance audit on disposable Android emulator. No real records."""
from pathlib import Path
import os,time,re,json
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
width=int(os.environ['QA_WIDTH']);height=int(os.environ['QA_HEIGHT']);scale=float(os.getenv('QA_SCALE','1'))
sh('cmd','uimode','night','no')
start_home('out/Ward-Planner-React-Native.apk',width,height,scale)
def visible(n):
 try:
  x,y,x2,y2=rect(n);return x>=0 and x2<=W*2 and x2>x+8 and y>=40 and y2>y+8 and y2<=H*2-72
 except (ValueError,TypeError):return False
def select(tree,value,resource=False,partial=False):
 hits=[]
 for n in tree.iter('node'):
  if not visible(n):continue
  vals=[(n.get(k) or "").casefold().strip() for k in (("resource-id",) if resource else ("text","content-desc","hint"))]
  q=value.casefold()
  if any((q in v if partial else (q==v or resource and v.endswith("/"+q))) for v in vals if v):hits.append(n)
 return next((n for n in hits if n.get('clickable')=='true'),hits[0] if hits else None)
def tapv(value,tag,resource=False,partial=False,scrollable=True):
 for i in range(14):
  n=select(hierarchy(capture(tag+"-"+str(i))),value,resource,partial)
  if n is not None:click_box(rect(n));return
  if scrollable:scroll()
  else:time.sleep(.5)
 raise AssertionError("Missing actual visible control "+value)
def top():
 for _ in range(8):scroll(False)
def route(name):
 top();tapv("Navigation menu","nav-"+name,scrollable=False);tapv(name,"route-"+name,scrollable=False)
 time.sleep(.7)
def expect_bg(hex_color,tag):
 target=tuple(bytes.fromhex(hex_color.lstrip("#")))
 for i in range(12):
  path=capture(tag+"-"+str(i));img=np.asarray(Image.open(path).convert("RGB"))
  # Outer page gutters must match the selected canvas. Exact pixels avoid
  # mistaking a dark modal/hero alone for the whole application theme.
  section=np.concatenate((img[125:-90,2:12,:],img[125:-90,-12:-2,:]),axis=1)
  count=int(np.sum(np.all(section==target,axis=2)))
  if count>max(120,section.shape[0]*3):
   print("Appearance pixels",width,scale,tag,hex_color,count,flush=True);return path
  time.sleep(.7)
 raise AssertionError("Expected canvas "+hex_color+" in "+tag)
def assert_cta(tag):
 if not (width>=1000 or width>=768 and width>height):return
 t=hierarchy(capture(tag+"-cta"))
 b=select(t,"New program");h=select(t,"Ward Program Planner");sub=select(t,"Prepare and conduct your meetings and activities.")
 assert b is not None and h is not None and sub is not None,"Wide CTA and copy must be visible together"
 bx,by,br,bd=rect(b);hx,hy,hr,hd=rect(h);sx,sy,sr,sd=rect(sub)
 assert br-bx>=378 and bd-by>=126 and abs(bx-hx)<=6 and abs(bx-sx)<=6 and by>=sd-3,(rect(b),rect(h),rect(sub))
 print("PASS actual wide Android CTA under subtitle",width,tag,rect(b),rect(h),rect(sub),flush=True)

# Dismiss only actual release notes if present.
page=hierarchy(capture("startup-notes"))
close=select(page,"Close")
if close is not None and (label(page,"What's new") is not None or label(page,"You're using the new version",True) is not None):click_box(rect(close))
expect_bg("#f7f9fa","light-baseline");capture("appearance-light-dashboard-"+str(width));assert_cta("light")
route("Settings");tapv("ward-appearance-dark","dark-setting",resource=True);expect_bg("#142336","dark-settings")
capture("appearance-dark-settings-"+str(width))
route("Dashboard");expect_bg("#142336","dark-dashboard");capture("appearance-dark-dashboard-"+str(width));assert_cta("dark");scroll();capture("appearance-dark-landscape-"+str(width))
route("Programs");expect_bg("#142336","dark-programs");tapv("Program actions: Sacrament Meeting","open-program-menu",partial=True);capture("appearance-dark-program-menu-"+str(width));tapv("ward-program-sheet-close","close-program-menu",resource=True,scrollable=False);time.sleep(.7)
top();tapv("Calendar","calendar");time.sleep(.7);expect_bg("#142336","dark-calendar");capture("appearance-dark-calendar-"+str(width))
route("Dashboard");tapv("Sacrament Meeting","new-program");tapv("Preview","preview");expect_bg("#142336","dark-preview-controls");capture("appearance-white-paper-preview-"+str(width));scroll();capture("appearance-white-paper-detail-"+str(width))
top();tapv("Back","preview-back");tapv("Conduct","conduct");expect_bg("#f7f9fa","conduct-light-independent")
try:tapv("Toggle night mode","conduct-night",scrollable=False)
except AssertionError:
 # Dynamic countdown prevents Android accessibility idle on some emulators.
 # The existing approved screenshot glyph matcher identifies actual moon control.
 icon("moon","conduct-night-glyph",True)
expect_bg("#102d44","conduct-original-night");capture("appearance-conduct-night-"+str(width))
tapv("Edit","conduct-edit",scrollable=False);expect_bg("#142336","return-to-dark-app")
sh("am","force-stop",pkg);sh("am","start","-W","-n",pkg+"/.MainActivity");time.sleep(3);expect_bg("#142336","persisted-dark-restart")
route("Settings");tapv("ward-appearance-system","system-setting",resource=True);expect_bg("#f7f9fa","system-light")
sh("cmd","uimode","night","yes");time.sleep(2);expect_bg("#142336","system-dark");capture("appearance-system-dark-"+str(width))
sh("cmd","uimode","night","no");time.sleep(2);expect_bg("#f7f9fa","system-light-restored")
sh("cmd","uimode","night","yes");time.sleep(2);expect_bg("#142336","system-dark-again")
top();tapv("ward-appearance-light","explicit-light",resource=True);expect_bg("#f7f9fa","explicit-light-over-dark-os");capture("appearance-light-override-"+str(width))
sh("cmd","uimode","night","no")
print("PASS actual Android Appearance at",width,height,scale,": Dark/Light/System, restart, responsive dashboard and menus, white document preview, independent Conduct mode.",flush=True)
