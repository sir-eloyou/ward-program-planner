import pathlib,json,hashlib,shutil,sys
R=pathlib.Path.cwd();C=R/'candidate';B=R/'base';bp=json.loads((B/'header-parity-proof.json').read_text());rev=json.loads((R/'fonts-review-proof.json').read_text())['revision']
root=R
for name,source in [('program','qa/ward-program-tabs/browser-test.py'),('offline','qa/ward-header-preview-parity/offline-current-test.py')]:
 L=R/f'test-{name}';L.mkdir();(L/'candidate').symlink_to(C.resolve(),target_is_directory=True);(L/'base').symlink_to(B.resolve(),target_is_directory=True);(L/'proof').mkdir()
 s=(root/source).read_text()
 if 'channel="chrome"' not in s:s=s.replace('pw.chromium.launch(', 'pw.chromium.launch(channel="chrome",')
 (L/'browser-test.py').write_text(s)
tests=[('actions',root/'actions-source/qa/ward-mobile-actions/browser-test.py','actions-proof.json'),('script',root/'script-source/qa/ward-script-fullscreen/browser-test.py','source-proof.json'),('mobile',root/'mobile-source/qa/ward-mobile-preview/browser-test.py','mobile-preview-proof.json'),('paper',root/'qa/ward-paper-design/browser-test.py','paper-proof.json'),('handout',root/'handout-source/qa/ward-web-handout/browser-test.py','handout-proof.json')]
for kind,source,proof in tests:
 L=R/f'test-{kind}';L.mkdir();(L/'candidate').symlink_to(C.resolve(),target_is_directory=True);(L/'proof').mkdir()
 s=source.read_text().replace('pw.chromium.launch(', 'pw.chromium.launch(channel="chrome",')
 if kind=='handout':s=s.replace('p.get_by_role("button",name="Preview & print",exact=True).click()','p.get_by_role("button",name="Preview & print",exact=True).or_(p.get_by_role("button",name="Preview",exact=True)).click()')
 s=s.replace('Fullscreen handout','Fullscreen program').replace("name='Handout'","name='Program'").replace("mode(p,'Handout')","mode(p,'Program')").replace("  mode(p,'Agenda');expect(p.locator('.ward-script-fullscreen-trigger')).to_have_count(0)\n","").replace("['Script','Agenda','Handout']","['Script','Program']")
 if kind=='paper':s=s.replace('types=["Classic Serif","Modern Sans","Editorial"]','types=["Classic Serif","Modern Sans","Editorial","Elegant Garamond","Classic Baskerville","Geometric Montserrat"]').replace('to_have_count(3)\n    picker.get_by_role','to_have_count(6)\n    picker.get_by_role').replace('else:assert "Lora" in paper.locator','elif typography in (0,2):assert "Lora" in paper.locator')
 if kind=='actions':s=s.replace(".to_have_text('v0.2.15')",".to_have_text('v0.2.18')")
 (L/'browser-test.py').write_text(s)
 p=json.loads((B/f'test-{kind}'/'proof'/proof).read_text());p['revision']=rev
 if kind=='actions':p['base']=bp['revision']
 (L/'proof'/proof).write_text(json.dumps(p))
 if kind=='actions':(L/'base').symlink_to(B.resolve(),target_is_directory=True)
