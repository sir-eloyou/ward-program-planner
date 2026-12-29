"""Actual saved-template card review: use existing app UI only, isolated disposable emulator."""
from pathlib import Path
import os,time,re,json,hashlib
src=Path('qa/program-browser-device.py').read_text().split('# Real Home has all eleven templates')[0]
src=src.replace("meta=json.loads(Path('out/ward-program-fixture-meta.json').read_text())\n","")
exec(compile(src,'qa/program-browser-device.py','exec'))
title='QA Short Template' if height<500 else 'QA Saved Template - Long Name for Ward Activity'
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
   # Exact visible input text, including short landscape keyboard-aware Rename.
   tree=hierarchy(capture(tag+'-typed'))
   field=matching(tree,resource,resource=True) if resource else next((n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None)
   assert field is not None and field.get('text')==value,('Exact typed name mismatch',value,field.attrib if field is not None else None)
   if height<500:
    p=capture(tag+'-typed-visible');x,y,x2,y2=rect(field);crop=Image.open(p).convert('L').crop((x+5,y+3,x2-5,y2-3));cp=p.with_name(p.stem+'-input-crop.png');crop.save(cp)
    from PIL import ImageOps
    if sum(crop.getdata())/max(1,crop.width*crop.height)<120:ImageOps.invert(crop).save(cp)
    read=sp.check_output(['tesseract',str(cp),'stdout','--psm','7'],stderr=sp.DEVNULL,timeout=15).decode()
    norm=lambda v:re.sub(r'[^a-z0-9]','',v.casefold());actual=norm(read);expected=norm(value)
    if actual.startswith('oa') and expected.startswith('qa') and actual[2:].startswith(expected[2:]):actual='qa'+actual[2:]
    assert actual.startswith(expected),('Typed template value not visible above short landscape IME',read)
   sh('input','keyevent','4');time.sleep(.7)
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
def actual_template_action(mode):
 last=None;stuck=0
 for attempt in range(45):
  tree=hierarchy(capture('save-template-'+mode+'-gutter-'+str(attempt)))
  node=matching(tree,'Save as template')
  if node is not None:click_box(rect(node));return
  sc=next((n for n in tree.iter('node') if n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and rect(n)[2]-rect(n)[0]>=W),None)
  assert sc is not None,'Actual editor scroll container missing'
  x,y,x2,y2=rect(sc)
  labels=tuple((n.get('text') or n.get('content-desc'),n.get('bounds')) for n in tree.iter('node') if n.get('text') or n.get('content-desc'))
  stuck=stuck+1 if labels==last else 0;last=labels
  assert stuck<6,'Actual editor did not scroll after alternating clear gutters'
  # Large text screenshot proves prior x=155 crossed interactive inputs.
  # Use only observed outer padding, alternate opposite gutter if no progress.
  gx=x+22 if stuck%2==0 else x2-22
  sh('input','swipe',str(gx),str(y2-80),str(gx),str(y+80),'520')
 raise AssertionError('Save as template did not appear within bounded real form traversal')
# Verify the seeded default Sacrament Meeting before making two real programs.
navigate('Programs');find('1 program','original-baseline-count');find('Sacrament Meeting','original-baseline-program')
navigate('Home')
# Create actual saved template using user entry point (built-in Fireside).
top_page();tapv('Fireside','create-fireside')
actual_template_action('saved-card-create') if height<500 else tapv('Save as template','save-as-template')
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
