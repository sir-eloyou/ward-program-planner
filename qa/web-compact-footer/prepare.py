"""Build isolated footer review from the already verified painted-hero artifact.
No live index/SW requests and no deploy. Other immutable public files are recovered
only if their SHA1 matches the exact original authorized deployment map."""
from pathlib import Path
import json,hashlib,re,urllib.request,shutil
A=Path('hero-proof');R=Path('ward-footer-review');BEFORE=R/'before';AFTER=R/'after'
m=json.loads((A/'manifest.json').read_text())
assert m['baseDeployment']=='dpl_9vgKCQxXx3UTcPewUVy6ErNrHW9A'
assert m['changes']['index.html']['sha256']=='93766297441784006e2cf9dfcef6cbbc57ba316ab75965f4f2130a7e9dffc67f'
assert m['changes']['sw.js']['sha256']=='7ea6ae0ba48e056fb982960f4c06851c769028a92097a41f4959df71c01cc1ec'
assert m['changes']['assets/valley-ridge-9de12df29efd.webp']['sha256']=='9de12df29efdaababd722d4b012400d9ee02ab3f7c56ea6e1318d5555ea889b7'
for name,meta in m['changes'].items():
 data=(A/'patch'/name).read_bytes()
 assert hashlib.sha256(data).hexdigest()==meta['sha256'],name
 p=BEFORE/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
sw=(BEFORE/'sw.js').read_text();paths=json.loads(re.search(r'^const assets=(\[.*\])$',sw,re.M).group(1))
for p in paths:
 if p=='/' or (BEFORE/p.lstrip('/')).exists():continue
 expected=m['originalPins'][p]
 req=urllib.request.Request('https://ward-program-planner.vercel.app'+p,headers={'User-Agent':'Ward Planner isolated compact footer review'})
 with urllib.request.urlopen(req,timeout=25) as r:data=r.read()
 assert hashlib.sha1(data).hexdigest()==expected,f'Pinned immutable source changed: {p}'
 dest=BEFORE/p.lstrip('/');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
shutil.copytree(BEFORE,AFTER,dirs_exist_ok=True)
html=(AFTER/'index.html').read_text();css=Path('qa/web-compact-footer/footer.css').read_text()
anchor='<div id="root">';assert html.count(anchor)==1
html=html.replace(anchor,'<style id="ward-compact-contact-footer-review">\n'+css+'\n</style>\n'+anchor,1)
(AFTER/'index.html').write_text(html)
# Exact isolated compare (only footer CSS injection; same current review APK
# links and data, module graph and service worker). No artifact for deployment.
for p in BEFORE.rglob('*'):
 if p.is_file() and p.name!='index.html':assert p.read_bytes()==(AFTER/p.relative_to(BEFORE)).read_bytes(),p
print('Prepared isolated footer review; original painted review and all other bytes unchanged',flush=True)
