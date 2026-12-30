import pathlib,shutil,json,hashlib,re,sys
R=pathlib.Path(sys.argv[1]); B=R/'base/candidate';C=R/'candidate';shutil.copytree(B,C)
proof=json.loads((R/'base/release-proof.json').read_text());old=proof['revision'];new='ward-refresh-20261230-mobile-actions-review-17'
assert old=='ward-refresh-20261230-mobile-preview-16'
for p,h in proof['files'].items():assert hashlib.sha256((B/p).read_bytes()).hexdigest()==h,p
s='''/* Mobile editor only. Keep Back on its own line and Share/Conduct together. */
@media screen and (max-width:679px){
#root main.wrap:has(>.ward-editor-columns)>.bar.heading.controls:has(>.buttons>.ward-desktop-preview){display:flex;flex-direction:column;align-items:flex-start;gap:8px}
#root main.wrap:has(>.ward-editor-columns)>.bar.heading.controls:has(>.buttons>.ward-desktop-preview)>.buttons{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:minmax(48px,auto);align-items:stretch;gap:8px;width:100%;min-width:0}
#root main.wrap:has(>.ward-editor-columns)>.bar.heading.controls:has(>.buttons>.ward-desktop-preview)>.buttons>button{box-sizing:border-box;min-width:0;width:100%;height:auto;min-height:48px;grid-column:auto;justify-content:center;align-items:center;text-align:center;white-space:normal;overflow-wrap:anywhere;line-height:1.2;padding:9px 8px;font-size:14px;gap:6px}
#root main.wrap:has(>.ward-editor-columns)>.bar.heading.controls:has(>.buttons>.ward-desktop-preview)>.buttons>button>svg{display:block;width:18px;height:18px;flex:0 0 18px}
}'''
name='ward-mobile-actions-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.css';(C/'assets'/name).write_text(s)
i=(B/'index.html').read_text();assert i.count(old)==1 and i.count('</html>')==1
(C/'index.html').write_text(i.replace(old,new).replace('</html>','<link rel="stylesheet" href="/assets/'+name+'">\n</html>'))
sw=(B/'sw.js').read_text();assert sw.count(old)==1;sw=sw.replace(old,new)
m=re.search(r'const assets=(\[.*?\])\n',sw);assert m
a=json.loads(m.group(1));a.append('/assets/'+name);assert len(set(a))==len(a);assert all((C/n.lstrip('/')).is_file() for n in a if n!='/')
sw=sw[:m.start(1)]+json.dumps(a,separators=(',',':'))+sw[m.end(1):];(C/'sw.js').write_text(sw)
(C/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
changed=['index.html','sw.js','ward-release.json','assets/'+name]
for p,h in proof['files'].items():
 if p not in changed:assert hashlib.sha256((C/p).read_bytes()).hexdigest()==h,p
out=R/'proof';out.mkdir(exist_ok=True)
(out/'actions-proof.json').write_text(json.dumps({'base':old,'revision':new,'style':name,'changed':{p:hashlib.sha256((C/p).read_bytes()).hexdigest() for p in changed},'allFiles':{f.relative_to(C).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in C.rglob('*') if f.is_file()}},indent=2)+'\n')
