"""Screen gallery using exact signed review APK and disposable synthetic data."""
from pathlib import Path
import os,time,re,json,shutil
source=Path('qa/program-browser-device.py').read_text()
prefix=source.split("\ndismiss_notes()\n# Real Home")[0]
exec(compile(prefix,'qa/program-browser-device.py','exec'))
def gallery(name):
 p=capture('gallery-'+name);print('GALLERY VERIFIED',name,str(p),flush=True);return p
def capture_route(name,fn):
 try:fn()
 except Exception as exc:print('GALLERY BLOCKED',name,str(exc),flush=True);capture('blocked-'+name)
def hide_ime():
 ime=sh('dumpsys','input_method')
 if re.search(r'(?:mInputShown|isInputViewShown)\s*=\s*true',ime,re.I):sh('input','keyevent','4');time.sleep(.7)
def template_gallery():
 navigate('Home');gallery('01-home')
 check('New program','home-create-cta');gallery('02-create-cta')
 tapv('New program','home-create-template-jump');check('Quick start','home-template-heading',forward=False);gallery('03-quick-start')
 for i in range(12):
  tree=hierarchy(capture('gallery-template-last-check-'+str(i)))
  leaf=next((n for n in tree.iter('node') if n.get('text')=='Fireside' and visible(n)),None)
  if leaf is not None:break
  scroll()
 else:raise AssertionError('Fireside text never fully entered actual viewport')
 gallery('04-all-templates-last')
def settings_gallery():
 navigate('Settings');gallery('10-settings')
 check('Stored locally · Unofficial app','settings-footer');gallery('11-settings-footer')
def language_gallery():
 navigate('Home');tapv('ward-header-language','open-language',resource=True,scrollable=False);check('English','language-menu',scrollable=False);gallery('12-language');tapv('Cancel','close-language',scrollable=False)
def program_gallery():
 navigate('Programs');check('24 programs','fixture-count');gallery('05-program-list')
 top_page();tapv('ward-program-view-grid','grid',resource=True);gallery('06-program-grid')
 top_page();tapv('Calendar','calendar');check('Month planner','calendar-heading');gallery('07-calendar')
 top_page();tapv('ward-program-view-list','list-return',resource=True)
def member_gallery():
 navigate('Members');check('Member directory','members-heading');gallery('08-members')
def editor_gallery():
 navigate('Programs');top_page();tapv('QA Program 01','editor-open',partial=True);gallery('13-editor')
 field=find('ward-member-input','editor-member-input',resource=True);click_box(rect(field));sh('input','text','Syn');time.sleep(.7)
 check('ward-member-suggestions','member-popup',resource=True,scrollable=False);check('Synthetic Member','member-option',scrollable=False);gallery('14-member-popup')
 tapv('Synthetic Member','select-synthetic-member',scrollable=False);hide_ime();check('Synthetic Member','member-selected');gallery('15-member-selected')
def hymn_gallery():
 # Open the actual hymn accordion and then the floating search.
 top_page();tapv('Opening hymn','open-hymn',partial=True)
 field=find('Search hymns by number or title','hymn-search');click_box(rect(field));sh('input','text','1');time.sleep(.9)
 check('#1','hymn-result',partial=True,scrollable=False);gallery('16-hymn-popup')
 hide_ime();top_page()
def preview_gallery():
 hide_ime();top_page();tapv('Preview','preview-open');gallery('17-preview-script')
 tapv('Agenda','preview-agenda');gallery('18-preview-agenda')
 tapv('Handout','preview-handout');gallery('19-preview-handout')
 check('Print / PDF','print-control');gallery('20-preview-print-controls')
 # The preview's print control is present and verified. No physical printing.
def dark_gallery():
 navigate('Settings');top_page();tapv('ward-appearance-dark','choose-dark',resource=True);time.sleep(.7);gallery('21-dark-settings')
 navigate('Home');gallery('22-dark-home');navigate('Programs');gallery('23-dark-programs');navigate('Members');gallery('24-dark-members')

dismiss_notes()
# Preserve actual first-launch screenshot already captured by observed startup helper.
for p in sorted(Path('screens').glob('startup-*.png')):
 if 'Skip for now' in (p.with_suffix('.xml').read_text() if p.with_suffix('.xml').exists() else ''):
  shutil.copyfile(p,Path('screens/gallery-00-welcome.png'));break
capture_route('home',template_gallery)
# Import only synthetic provided fixture through the existing real restore path.
restore=source[ source.index("# Import synthetic JSON"):source.index("\nnavigate('Programs')\ncheck('24 programs'") ]
exec(compile(restore,'qa/program-browser-device.py','exec'))
capture_route('programs',program_gallery)
capture_route('members',member_gallery)
capture_route('settings',settings_gallery)
capture_route('language',language_gallery)
capture_route('editor-member',editor_gallery)
capture_route('hymn',hymn_gallery)
capture_route('preview',preview_gallery)
capture_route('dark',dark_gallery)
print('Gallery captured',width,height,scale,flush=True)
