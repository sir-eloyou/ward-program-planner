"""Actual saved-template card review: use existing app UI only, isolated disposable emulator."""
from pathlib import Path
import os,time,re,json,hashlib
src=Path('qa/program-browser-device.py').read_text().split('# Real Home has all eleven templates')[0]
src=src.replace("meta=json.loads(Path('out/ward-program-fixture-meta.json').read_text())\n","")
exec(compile(src,'qa/program-browser-device.py','exec'))
title='QA Saved Template - Long Name for Ward Activity'
renamed='QA Renamed Template'
def fill_field(value,tag,resource=None,replace=False):
 for attempt in range(8):
  tree=hierarchy(capture(tag+'-field-'+str(attempt)))
  node=matching(tree,resource,resource=True) if resource else next((n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None)
  if node is not None:
   click_box(rect(node))
   if replace:
    sh('input','keyevent','KEYCODE_MOVE_END')
    sh('input','keyevent',*(['KEYCODE_DEL']*len(title)))
   sh('input','text',value.replace(' ','%s'));time.sleep(.5)
   sh('input','keyevent','4');time.sleep(.5)
   return
  time.sleep(.4)
 raise AssertionError('No visible actual editable field: '+tag)
def template_card(tag,expected):
 find('ward-saved-template-card',tag+'-card',resource=True,forward=True)
 # Large-text layouts may clip the top/bottom; require actual visible card,
 # title and action together before claiming complete display.
 for i in range(8):
  tree=hierarchy(capture(tag+'-layout-'+str(i)))
  card=matching(tree,'ward-saved-template-card',resource=True)
  name=matching(tree,expected)
  use=matching(tree,'ward-use-template',resource=True)
  menu=matching(tree,'ward-saved-template-menu',resource=True)
  if all(n is not None for n in (card,name,use,menu)):
   a,b,c,d=map(rect,(card,name,use,menu))
   # Android accessibility reports clipped bounds for a card partially under
   # the fixed bottom tabs. Move it fully into the observed ScrollView before
   # asserting full touch target heights, without weakening geometry gates.
   if content_bounds:
    _,viewportTop,_,viewportBottom=content_bounds
    if a[3]>=viewportBottom-2:
     scroll(True);continue
    if a[1]<=viewportTop+2:
     scroll(False);continue
   assert c[3]-c[1]>=96 and d[3]-d[1]>=96 and d[2]-d[0]>=96,('Touch target',c,d)
   assert a[0]<=b[0] and b[2]<=d[0] and d[2]<=a[2] and c[0]>=a[0] and c[2]<=a[2],('Card geometry',a,b,c,d)
   capture(tag)
   return
  scroll()
 raise AssertionError('Complete template card not visible: '+tag)
# Verify the seeded default Sacrament Meeting before making two real programs.
navigate('Programs');find('1 program','original-baseline-count');find('Sacrament Meeting','original-baseline-program')
navigate('Home')
# Create actual saved template using user entry point (built-in Fireside).
top_page();tapv('Fireside','create-fireside')
tapv('Save as template','save-as-template')
fill_field(title,'create-template')
tapv('Save','save-template-confirm',scrollable=False)
time.sleep(1)
template_card('template-light-long-title',title)
tapv('ward-saved-template-menu','template-menu',resource=True,scrollable=False)
find('Rename','rename-action',scrollable=False)
find('Delete','delete-action',scrollable=False)
capture('template-light-actions')
tapv('Rename','rename-action',scrollable=False)
find('ward-template-rename-name','rename-field',resource=True,scrollable=False)
capture('template-rename-prefilled')
fill_field(renamed,'rename-template','ward-template-rename-name',True)
tapv('Save','rename-confirm',scrollable=False);time.sleep(1)
template_card('template-light-renamed',renamed)
# Use creates distinct program with the renamed title; existing original
# program and saved template are not modified/deleted by use.
tapv('ward-use-template','use-template',resource=True,scrollable=False)
find(renamed,'used-template-program',partial=True)
capture('template-used-editor')
navigate('Programs')
find('3 programs','three-programs-preserved')
for expected in (renamed,'Fireside','Sacrament Meeting'):find(expected,'preserved-'+expected)
# Change appearance through the real Settings route and capture dark.
navigate('Settings')
tapv('ward-appearance-dark','set-dark',resource=True)
navigate('Home')
template_card('template-dark-renamed',renamed)
tapv('ward-saved-template-menu','template-dark-menu',resource=True,scrollable=False)
find('Rename','dark-rename-action',scrollable=False);find('Delete','dark-delete-action',scrollable=False)
capture('template-dark-actions')
tapv('Delete','delete-template-menu',scrollable=False)
find('Delete?','delete-confirmation',scrollable=False)
capture('template-delete-confirmation')
tapv('Cancel','cancel-delete',scrollable=False)
template_card('template-retained-after-cancel',renamed)
# Relaunch to prove rename is durable.
sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(2);dismiss_notes();navigate('Home')
template_card('template-retained-after-restart',renamed)
tapv('ward-saved-template-menu','delete-menu-retry',resource=True,scrollable=False)
tapv('Delete','delete-now',scrollable=False);tapv('OK','confirm-delete',scrollable=False);time.sleep(1)
top_page();tree=hierarchy(capture('template-deleted-top'))
assert matching(tree,'ward-saved-template-card',resource=True) is None
find('Fireside','templates-remain')
tree=hierarchy(capture('template-deleted-end'))
assert matching(tree,'Saved templates') is None and matching(tree,'ward-saved-template-card',resource=True) is None
navigate('Programs');find('3 programs','three-programs-retained-after-delete')
for expected in (renamed,'Fireside','Sacrament Meeting'):find(expected,'retained-'+expected)
capture('template-programs-retained')
(root/'saved-template-proof.json').write_text(json.dumps({"width":width,"height":height,"fontScale":scale,"apkSha256":hashlib.sha256(Path('out/Ward-Planner-React-Native.apk').read_bytes()).hexdigest(),"verified":["real save","long title geometry","dark and light","prefilled rename","use creates distinct program","cancel delete","restart retention","confirmed template deletion only","baseline plus two created programs retained"]},indent=2))
print("PASS actual save, use, rename, cancellation, persistence, delete, light and dark, preserved programs")
