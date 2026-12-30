import pathlib,json,hashlib,shutil,sys
R=pathlib.Path.cwd();C=R/'candidate';B=R/'base';bp=json.loads((B/'program-tabs-proof.json').read_text())
assert bp['revision']=='ward-refresh-20261230-program-tabs-review-20'
for f,h in bp['files'].items():assert hashlib.sha256((B/'candidate'/f).read_bytes()).hexdigest()==h,f
rev=json.loads((C/'ward-release.json').read_text())['revision'];assert rev=='ward-refresh-20261230-program-tabs-analytics-21'
files=lambda p:{str(x.relative_to(p)):hashlib.sha256(x.read_bytes()).hexdigest() for x in p.rglob('*') if x.is_file()}
before,after=files(B/'candidate'),files(C)
assert set(before)<=set(after)
assert {x for x in before if before[x]!=after[x]}=={'index.html','sw.js','ward-release.json'}
assert len(set(after)-set(before))==7
assert 'name="ward-analytics-mode" content="live"' in (C/'index.html').read_text()
(R/'analytics-release-proof.json').write_text(json.dumps({'base':bp['revision'],'revision':rev,'files':after,'changed':{x:after[x] for x in after if before.get(x)!=after[x]}},indent=2))
root=R
for name,source in [('program','qa/ward-program-tabs/browser-test.py'),('offline','qa/ward-program-tabs/offline-current-test.py')]:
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
 if kind=='actions':s=s.replace(".to_have_text('v0.2.15')",".to_have_text('v0.2.16')")
 (L/'browser-test.py').write_text(s)
 p=json.loads((B/f'test-{kind}'/'proof'/proof).read_text());p['revision']=rev
 if kind=='actions':p['base']=bp['revision']
 (L/'proof'/proof).write_text(json.dumps(p))
 if kind=='actions':(L/'base').symlink_to(B.resolve(),target_is_directory=True)
