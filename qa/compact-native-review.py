"""Review-only compact controls on disposable Android emulators; no real records."""
from pathlib import Path
import os,time,re
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
width=int(os.environ.get('QA_WIDTH','390'));height={320:740,390:844,768:1024,1366:900}.get(width,844)
start_home('out/Ward-Planner-React-Native.apk',width,height)
# v0.2.9 shows release notes once after advisory; dismiss only the visible app modal.
page=hierarchy(capture('post-start-'+str(width)))
if label(page,"What's new") is not None or label(page,"You're using the new version",True) is not None:tap('Close','release-notes-'+str(width),scrollable=False)

def physically_visible(n):
 try:
  x,y,x2,y2=rect(n)
  return x>=0 and x2<=W*2 and x2>x+10 and y>=50 and y2>y+10 and y2<=H*2-110
 except (ValueError,TypeError):return False
def tap(text,name,*,dynamic=False,scrollable=True,partial=False):
 q=text.casefold().replace("’","'")
 for i in range(14):
  pic=capture(name+f"-{width}-{i}");tree=ocr_tree(pic) if dynamic else hierarchy(pic)
  matches=[]
  for n in tree.iter("node"):
   if not physically_visible(n):continue
   if n.get('package') not in (None,pkg,'android'):continue
   vals=[(n.get(k) or "").casefold().replace("’","'").strip() for k in ('text','content-desc')]
   if any(v and (q in v if partial else q==v) for v in vals):matches.append(n)
  if matches:
   choice=next((n for n in matches if n.get('clickable')=='true'),matches[0])
   click_box(rect(choice));return
  if scrollable:scroll()
  else:time.sleep(.5)
 raise AssertionError('Cannot observe physically visible '+text)
def field(label_name,value,tag):
 for i in range(12):
  pic=capture(tag+'-field-'+str(i));tree=hierarchy(pic)
  target=next((n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and physically_visible(n) and label_name.lower() in ((n.get('text') or '')+' '+(n.get('content-desc') or '')+' '+(n.get('hint') or '')).lower()),None)
  if target is not None:
   click_box(rect(target));time.sleep(.55)
   focus_tree=hierarchy(capture(tag+'-focus-'+str(width)+'-'+str(i)))
   focus=next((n for n in focus_tree.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.EditText' and n.get('focused')=='true' and label_name.lower() in ((n.get('content-desc') or '')+' '+(n.get('text') or '')+' '+(n.get('hint') or '')).lower()),None)
   if focus is None:
    time.sleep(.5);continue
   sh('input','text',value.replace(' ','%s'));time.sleep(1);return
  scroll()
 raise AssertionError('Missing visible input '+label_name)
tap('Members','member-open')
field('Search or add a name','Synthetic Ada','member-search')
tap('Save','member-save')
def hide_keyboard():
 ime=sh('dumpsys','input_method')
 if re.search(r'(?:mInputShown|mShowRequested)=true',ime):sh('input','keyevent','4');time.sleep(.5)
hide_keyboard()
capture('compact-directory-one-'+str(width))
field('Search or add a name','Synthetic Bea','member-add-second')
sh('input','keyevent','66');time.sleep(.7);hide_keyboard()
tap('Synthetic Bea','member-second-saved')
capture('compact-directory-many-'+str(width))
# Confirm localized layout on the same two synthetic saved names.
for current,language in [('English','Tagalog'),('Tagalog','Cebuano'),('Cebuano','Bikol (Bicolano)'),('Bikol (Bicolano)','English')]:
 for _ in range(5):scroll(False)
 tap('— '+current,'lang-'+language,partial=True,scrollable=False)
 tap(language,'choose-'+language,scrollable=False)
 tap('Synthetic Bea','localized-'+language)
 capture('compact-directory-'+str(width)+'-'+re.sub('[^A-Za-z]+','-',language))

tap('Synthetic Ada','member-history')
capture('compact-directory-history-'+str(width))
tap('Remove from saved names: Synthetic Ada','member-remove')
tap('Cancel','member-cancel')
tap('Remove from saved names: Synthetic Ada','member-remove-confirm')
tap('OK','member-approved')
tap('Remove from saved names: Synthetic Bea','member-remove-second')
tap('OK','member-remove-second-confirm')
capture('compact-directory-empty-'+str(width))
# Cleanly re-open synthetic program from main quick-start and confirm search.
for _ in range(8):scroll(False)
tap('Sacrament Meeting','new-program')
tap('Opening hymn','opening-hymn',partial=True)
field('Search hymns by number or title','Spirit','hymn-search')
capture('compact-hymn-keyboard-'+str(width))
tap('The Spirit of God','hymn-result',partial=True)
proof=hierarchy(capture('compact-hymn-selected-'+str(width)))
assert label(proof,'#2 · The Spirit of God',True) is not None,'Selected summary did not change to the actual hymn'
assert label(proof,'No hymn selected') is None,'Hymn remains unselected'
hide_keyboard()
# Explicit Bikol edition must not overwrite existing other-edition data.
for _ in range(4):scroll(False)
tap('Hymn edition · Match program language','edition-select',partial=False)
modal=hierarchy(capture('edition-dialog-'+str(width)))
assert label(modal,'Match program language') is not None and label(modal,'Cancel') is not None,'Edition picker did not open'
tap('Bikol (Bicolano)','edition-bikol',scrollable=False)
field('Search Bikol hymns by number or title','16','bikol-search')
capture('compact-bikol-keyboard-'+str(width))
tap('An Paratubos Nagadan','bikol-result',partial=True)
tap('OK','bikol-confirm',scrollable=False)
proof=hierarchy(capture('compact-bikol-selected-'+str(width)))
assert label(proof,'#16 · An Paratubos Nagadan',True) is not None,'Bikol selection not actually saved'
print('PASS actual compact Android directory and selected English/Bikol hymn summaries',width,flush=True)
