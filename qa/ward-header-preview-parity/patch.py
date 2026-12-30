import pathlib,shutil,re,json,hashlib,sys
R=pathlib.Path(sys.argv[1]);B=R/'base/candidate';C=R/'candidate';bp=json.loads((R/'base/android18-web-proof.json').read_text())
old=bp['revision'];new='ward-refresh-20261230-header-preview-parity-review-23';assert old=='ward-refresh-20261230-android18-22'
files=lambda p:{f.relative_to(p).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}
assert files(B)==bp['files']
shutil.copytree(B,C)
css=(R/'parity.css').read_bytes();name='ward-header-preview-parity-'+hashlib.sha256(css).hexdigest()[:12]+'.css';(C/'assets'/name).write_bytes(css)
idx=(B/'index.html').read_text().replace(old,new);assert idx.count('</html>')==1
(C/'index.html').write_text(idx.replace('</html>','<link rel="stylesheet" href="/assets/'+name+'">\n</html>'))
sw=(B/'sw.js').read_text().replace(old,new);m=re.search(r'const assets=(\[.*?\])\n',sw);assert m
a=json.loads(m.group(1));a.append('/assets/'+name);assert len(set(a))==len(a) and all((C/n.lstrip('/')).is_file() for n in a if n!='/')
(C/'sw.js').write_text(sw[:m.start(1)]+json.dumps(a,separators=(',',':'))+sw[m.end(1):])
(C/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
before=bp['files'];after=files(C)
assert {n for n in before if before[n]!=after[n]}=={'index.html','sw.js','ward-release.json'}
assert set(after)-set(before)=={'assets/'+name}
assert 'name="ward-analytics-mode" content="live"' in (C/'index.html').read_text()
assert 'apk-download-counter-35ceb53384ce.js' in (C/'index.html').read_text() and 'ward-android-banner-8b03c03651da.js' in (C/'index.html').read_text()
(R/'header-parity-proof.json').write_text(json.dumps({'base':old,'revision':new,'css':name,'files':after,'changed':{n:after[n] for n in after if before.get(n)!=after[n]}},indent=2)+'\n')
print('PASS exact current source retained, screen-only parity CSS',name)
