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
def template(mode):
 navigate('Programs');top_page();card=find('ward-program-open','open-template-program-'+mode,resource=True);assert 'QA Program 01' in (card.get('content-desc') or '')
 click_box(rect(card));hierarchy(capture('template-editor-'+mode));top_page();tapv('Save as template','save-template-'+mode,forward=False)
 field=find('ward-prompt-input','template-name-'+mode,resource=True,scrollable=False);click_box(rect(field))
 name='QA '+mode.title()+' Template'
 sh('input','text',name.replace(' ','%s'));time.sleep(.5)
 field=find('ward-prompt-input','typed-template-'+mode,resource=True,scrollable=False)
 assert field.get('text')==name,'Actual template input must contain typed name'
 capture('verified-template-typed-'+mode)
 # After observing the actual keyboard, dismiss it once to expose Save.
 t=hierarchy(capture('template-keyboard-'+mode))
 if any('inputmethod' in (n.get('package') or '') for n in t.iter('node')):sh('input','keyevent','4');time.sleep(.5)
 field=find('ward-prompt-input','template-after-keyboard-'+mode,resource=True,scrollable=False)
 assert field.get('text')==name,'Typed name must remain after keyboard dismissal'
 capture('verified-template-name-'+mode);tapv('Save','confirm-template-'+mode,scrollable=True)
 check(name,'template-saved-'+mode);capture('verified-template-saved-'+mode)
for mode in ['light','dark']:
 theme(mode);statuses(mode);template(mode)
# Both newly created templates must survive normal restart.
content_bounds=None;sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(4);dismiss_notes();navigate('Home')
check('QA Light Template','retained-light-template');check('QA Dark Template','retained-dark-template');capture('verified-retained-templates')
print('PASS actual native Light/Dark typed template names, saved and retained templates, spaced/selected status filters and exact counts',width,height,scale,flush=True)
