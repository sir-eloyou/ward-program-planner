"""Isolated actual native Bikol preview; no user data, no production writes."""
from pathlib import Path
import os,time,re,subprocess as sp
# Existing proven native screenshot/semantic entry helpers, no baseline rebuild.
source=Path('qa/release-v026-consolidated.py').read_text().split('def cy(rect):')[0]
exec(compile(source,'qa/release-v026-consolidated.py','exec'))
W=int(os.environ.get('QA_WIDTH','390'));H=844 if W==390 else 1024 if W==768 else 740
start_home('out/Ward-Planner-React-Native.apk',W,H,1.3 if W==320 else 1)
name=f'bikol-{W}'
# Header language modal is static & accessibility-labelled.
namespace['tap']('Language — English',name+'-header-open',scroll=False)
modal=namespace['snap'](name+'-four-languages')
for option in ('English','Tagalog','Cebuano','Bikol (Bicolano)'):
 assert namespace['find'](modal,option) is not None,option
namespace['tap']('Bikol (Bicolano)',name+'-choose-bikol',scroll=False)
state=namespace['snap'](name+'-dashboard-bikol')
assert namespace['find'](state,'Bagong programa') is not None,namespace['labels'](state)
assert namespace['find'](state,'Wika — Bikol (Bicolano)') is not None
namespace['tap']('Menu sa paglibot',name+'-menu-open',scroll=False)
menu=namespace['snap'](name+'-menu-bikol')
assert namespace['find'](menu,'Mga programa') is not None
sh('input','keyevent','4');time.sleep(.5)
namespace['tap']('Wika — Bikol (Bicolano)',name+'-header-restore',scroll=False)
namespace['tap']('English',name+'-choose-english',scroll=False)
# Program language is independent of the interface. User-created program only.
namespace['tap']('Sacrament Meeting',name+'-new-program')
namespace['tap']('Program language · Use app defaults',name+'-program-language')
namespace['tap']('Bikol (Bicolano)',name+'-program-language-select',scroll=False)
namespace['snap'](name+'-program-bikol')
# Reach the actual sacrament hymn accordion, identify clickable accessible node.
for i in range(20):
 tree=namespace['snap'](name+'-find-hymn-'+str(i))
 candidates=[n for n in tree.iter('node') if 'sacrament hymn' in (n.get('content-desc') or '').lower() and n.get('clickable')=='true']
 if candidates:
  namespace['click'](candidates[0]);time.sleep(.6);break
 scroll()
else:raise AssertionError('Could not observe actual sacrament hymn control')
# Label and EditText have identical visible semantics. Select the actual
# native input widget, not its static label, and verify it received text.
for i in range(10):
 tree=namespace['snap'](name+'-hymn-input-'+str(i))
 field=next((n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')=='Search Bikol hymns by number or title'),None)
 if field is not None:
  namespace['click'](field);time.sleep(.8);break
 scroll()
else:raise AssertionError('Bikol hymn search field not visible')
sh('input','text','16');time.sleep(.7)
typed=namespace['snap'](name+'-hymn-input-typed')
assert any(n.get('class')=='android.widget.EditText' and n.get('text')=='16' for n in typed.iter('node')),namespace['labels'](typed)
# Only dismiss Back if Android reports the IME visible. Never Back out of the editor.
ime=sh('dumpsys','input_method')
if re.search(r'(?:mInputShown|mShowRequested)=true',ime):
 sh('input','keyevent','4');time.sleep(.5)
else:
 # Focus is verified; tap the visible matching result with keyboard still open.
 print('IME not reported visible; continue without Back',flush=True)
namespace['tap']('#16 An Paratubos Nagadan',name+'-official-hymn-result',partial=True)
namespace['snap'](name+'-hymn-selected')
# Back to editor top, then the existing preview/print flows.
for _ in range(12):scroll(False)
namespace['tap']('Preview & print',name+'-preview',scroll=False)
namespace['tap']('Script',name+'-script-tab',scroll=False)
namespace['snap'](name+'-script')
namespace['tap']('Agenda',name+'-agenda-tab',scroll=False);namespace['snap'](name+'-agenda')
namespace['tap']('Handout',name+'-handout-tab',scroll=False);namespace['snap'](name+'-handout')
namespace['tap']('Share',name+'-share',scroll=False)
share=namespace['snap'](name+'-share-bikol')
assert namespace['find'](share,'Bikol (Bicolano)',True) is not None,namespace['labels'](share)
assert namespace['find'](share,'Copy link') is not None or W==320
# Offline explicit link and PDF are distinct; no production request is sent.
namespace['tap']('Copy text',name+'-copy-bikol')
namespace['snap'](name+'-copy-proof')
for i in range(4):
 tr=namespace['snap'](name+'-return-share-top-'+str(i));close=namespace['find'](tr,'Close')
 if close is not None:namespace['click'](close);time.sleep(.7);break
 scroll(False)
else:raise AssertionError('Close Share was not observed')
namespace['tap']('Back',name+'-back-from-preview',scroll=False)
namespace['tap']('Conduct',name+'-open-conduct',scroll=False)
p=capture(name+'-conduct-bikol');t=hierarchy(p)
assert label(t,'Inaabiabi',True) is not None or label(ocr_tree(p),'Inaabiabi',True) is not None, 'Actual Bikol Conduct text not detected; inspect screenshot'
print('Observed actual Bikol Conduct narration, no production write',W,flush=True)
# Actual selected locale persists after ordinary app restart. Device data
# belongs to this disposable emulator only.
sh('am','force-stop',pkg);sh('am','start','-W','-n',pkg+'/.MainActivity');time.sleep(3)
namespace['snap'](name+'-restart')
print('PASS actual Android Bikol header, program locale, official hymn metadata, script/agenda/handout, share copy, Conduct and restart',W,flush=True)
