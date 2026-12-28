"""Review-only compact controls on disposable Android emulators; no real records."""
from pathlib import Path
import os,time,re
src=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(src,'qa/release-v026-consolidated.py','exec'))
width=int(os.environ.get('QA_WIDTH','390'));height={320:740,390:844,768:1024,1366:900}.get(width,844)
start_home('out/Ward-Planner-React-Native.apk',width,height)
def field(label_name,value,tag):
 for i in range(12):
  pic=capture(tag+'-field-'+str(i));tree=hierarchy(pic)
  target=next((n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and label_name.lower() in ((n.get('text') or '')+' '+(n.get('content-desc') or '')+' '+(n.get('hint') or '')).lower()),None)
  if target is not None:
   click_box(rect(target));sh('input','text',value.replace(' ','%s'));time.sleep(1);return
  scroll()
 raise AssertionError('Missing visible input '+label_name)
tap('Members','member-open')
field('Search or add a name','Synthetic Ada','member-search')
tap('Save','member-save')
capture('compact-directory-one-'+str(width))
tap('Synthetic Ada','member-history')
capture('compact-directory-history-'+str(width))
tap('Remove from saved names: Synthetic Ada','member-remove')
tap('Cancel','member-cancel')
tap('Remove from saved names: Synthetic Ada','member-remove-confirm')
tap('OK','member-approved')
capture('compact-directory-empty-'+str(width))
# Cleanly re-open synthetic program from main quick-start and confirm search.
for _ in range(8):scroll(False)
tap('Sacrament Meeting','new-program')
tap('Opening hymn','opening-hymn',partial=True)
field('Search hymns by number or title','Spirit','hymn-search')
capture('compact-hymn-keyboard-'+str(width))
tap('The Spirit of God','hymn-result',partial=True)
capture('compact-hymn-selected-'+str(width))
print('PASS actual compact Android directory and hymn selection',width,flush=True)
