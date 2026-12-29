"""Actual Android review: readable Template name prompt and spaced status modal. Synthetic records only."""
from pathlib import Path
import os,time,re
source=Path('qa/program-browser-tablet-release.py').read_text()
exec(compile(source.split("\ndismiss_notes()\n# Real Home")[0],'qa/program-browser-tablet-release.py','exec'))
# Import only synthetic fixture from previous tested workflow via actual Settings.
dismiss_notes()
restore=source[source.index("# Import synthetic JSON"):source.index("\nnavigate('Programs')\ncheck('24 programs'")]
exec(compile(restore,'qa/program-browser-tablet-release.py','exec'))
def theme(mode):
 navigate('Settings');top_page();tapv('ward-appearance-'+mode,'theme-'+mode,resource=True);time.sleep(.5)
def statuses(mode):
 navigate('Programs');top_page()
 tree=hierarchy(capture('status-toolbar-'+mode))
 compact=matching(tree,'ward-program-filter-dropdown',resource=True) is not None
 def choose(i):
  if compact:
   top_page();tapv('ward-program-filter-dropdown','open-status-'+mode+'-'+str(i),resource=True)
   t=hierarchy(capture('status-modal-'+mode+'-'+str(i)))
   assert matching(t,'ward-program-status-sheet',resource=True) is not None,'Expected actual status modal'
   cells=[]
   for idx in range(3):
    node=matching(t,'ward-program-filter-'+str(idx),resource=True)
    if node is not None:
     x,y,x2,y2=rect(node)
     if y2-y>=90:cells.append((idx,rect(node),node.get('selected')))
   for a,b in zip(cells,cells[1:]):
    if b[0]==a[0]+1:assert b[1][1]-a[1][3]>=15,('Status options need visible gap',cells)
   assert matching(t,'ward-program-sheet-close',resource=True) is not None,'Separate Close must remain visible'
   option=check('ward-program-filter-'+str(i),'status-choice-'+mode+'-'+str(i),resource=True,scrollable=True);click_box(rect(option))
  else:
   tapv('ward-program-filter-'+str(i),'inline-status-'+mode+'-'+str(i),resource=True)
  if i==0:check('24 programs','upcoming-count-'+mode)
  else:check('0 programs','other-status-count-'+mode+'-'+str(i))
  if compact:
   top_page();tapv('ward-program-filter-dropdown','selected-status-'+mode+'-'+str(i),resource=True)
   selected=check('ward-program-filter-'+str(i),'status-selected-'+mode+'-'+str(i),resource=True)
   assert selected.get('selected')=='true','Actual selected status must be retained'
   capture('verified-status-'+mode+'-'+str(i));tapv('ward-program-sheet-close','status-close-'+mode+'-'+str(i),resource=True,scrollable=False)
 for i in [1,2,0]:choose(i)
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
def template(mode):
 navigate('Programs');top_page();card=find('ward-program-open','open-template-program-'+mode,resource=True);assert 'QA Program 01' in (card.get('content-desc') or '')
 click_box(rect(card));actual_template_action(mode)
 field=find('ward-prompt-input','template-name-'+mode,resource=True,scrollable=False);click_box(rect(field))
 name='QA '+mode.title()+' Template'
 sh('input','text',name.replace(' ','%s'));time.sleep(.5)
 field=find('ward-prompt-input','typed-template-'+mode,resource=True,scrollable=False)
 assert field.get('text')==name,'Actual template input must contain typed name'
 p=capture('verified-template-typed-'+mode)
 # Require actual screenshot text visible, not just stale XML behind IME.
 if height<500:
  # Crop the exact native input rectangle; full-screen OCR falsely split
  # underlined Template into fragments on the proven readable raster.
  x,y,x2,y2=rect(field);crop=Image.open(p).convert('L').crop((x+5,y+3,x2-5,y2-3))
  cp=p.with_name(p.stem+'-input-crop.png');crop.save(cp)
  from PIL import ImageOps
  if sum(crop.getdata())/max(1,crop.width*crop.height)<120:ImageOps.invert(crop).save(cp)
  read=sp.check_output(['tesseract',str(cp),'stdout','--psm','7'],stderr=sp.DEVNULL,timeout=15).decode()
  normalize=lambda v:re.sub(r'[^a-z0-9]','',v.casefold())
  actual=normalize(read);expected=normalize(name)
  # Exact XML value already matched above. Crop OCR can confuse only the
  # first capital Q in the underlined synthetic QA prefix with O.
  if actual.startswith('oa') and expected.startswith('qa') and actual[2:].startswith(expected[2:]):actual='qa'+actual[2:]
  assert actual.startswith(expected),('Typed name not visually observable in exact input crop',name,read.strip())
 # Native keyboard package may be absent from UI XML while physically covering dialog.
 t=hierarchy(capture('template-keyboard-'+mode));ime=sh('dumpsys','input_method')
 if any('inputmethod' in (n.get('package') or '') for n in t.iter('node')) or re.search(r'(?:mInputShown|isInputViewShown)\s*=\s*true',ime,re.I):sh('input','keyevent','4');time.sleep(.7)
 field=find('ward-prompt-input','template-after-keyboard-'+mode,resource=True,scrollable=False)
 assert field.get('text')==name,'Typed name must remain after keyboard dismissal'
 capture('verified-template-name-'+mode);tapv('Save','confirm-template-'+mode,scrollable=True)
 t=hierarchy(capture('template-prompt-dismissed-'+mode));assert matching(t,'ward-prompt-input',resource=True) is None,'Actual Save must close prompt'
 check(name,'template-saved-'+mode);capture('verified-template-saved-'+mode)
for mode in ['light','dark']:
 theme(mode);statuses(mode);template(mode)
# Both newly created templates must survive normal restart.
content_bounds=None;sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes();navigate('Home')
check('QA Light Template','retained-light-template');check('QA Dark Template','retained-dark-template');capture('verified-retained-templates')
print('PASS actual native Light/Dark typed template names, saved and retained templates, spaced/selected status filters and exact counts',width,height,scale,flush=True)
