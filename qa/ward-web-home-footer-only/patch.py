"""Review-only Home navigation and footer correction from exact live v0.2.12 web source."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib,json,sys,shutil
base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();proof=Path(sys.argv[3]).resolve();proof.mkdir(parents=True,exist_ok=True)
manifest=json.loads((base/'deployment-manifest.json').read_text())
assert manifest['revision']=='ward-refresh-20261229-7' and manifest['tag']=='v0.2.12-rn-preview.1'
for item in manifest['assets']:
 p=base/item['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],item['path']
shutil.copytree(base/'public',out)
old='index-member-picker-a67efab206ce.js'
source=(out/'assets'/old).read_bytes();assert hashlib.sha1(source).hexdigest()=='fa947025fe47d21a2446869b77fdb701ad82cb35'
oldrev=manifest['revision'];newrev='ward-refresh-20261229-home-only-8-review'
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
s=source.decode()
# The existing Home is the SPA view named home; no global CSS hiding or data/schema changes.
s=once(s,'!L&&E!==`home`&&n.jsxs(`footer`,{children:', '!L&&E===`home`&&n.jsxs(`footer`,{children:')
s=once(s,'Ce=[`Dashboard|Dashboard|Dashboard`,','Ce=[`Home|Home|Home`,')
# Remove only the duplicate Home browsing section. All program controls/cards are unchanged.
s=once(s,'(B===0||B===1)&&n.jsxs(n.Fragment,{children:[B===0&&n.jsxs(`div`,{className:`bar heading`,children:[n.jsx(`h2`,{children:F(`My programs|Mga programa ko|Akong mga programa`)})]}),wpControls()', 'B===1&&n.jsxs(n.Fragment,{children:[wpControls()')
# Since saved programs no longer appear on Home, both new and edited programs return
# to their dedicated Programs page; retain the existing Members-origin return.
s=once(s,'wpSetEditorReturn(E===`members`?`members`:`home`)','wpSetEditorReturn(E===`members`?`members`:`list`)')
asset='index-home-only-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js';(out/'assets'/asset).write_text(s)
for f in [out/'index.html',out/'sw.js']:
 f.write_text(once(once(f.read_text(),old,asset),oldrev,newrev))
(out/'ward-release.json').write_text(json.dumps({'revision':newrev})+'\n')
# Confirm the release updater, cumulative count, links, and original immutable assets are intact.
counter='assets/apk-download-counter-f3a124edb86f.js'
assert (out/counter).read_bytes()==(base/'public'/counter).read_bytes()
assert 'v0.2.12-rn-preview.1' in (out/counter).read_text()
assert (out/'assets'/old).exists()
for f in (base/'public').rglob('*'):
 if f.is_file() and str(f.relative_to(base/'public')) not in ('index.html','sw.js','ward-release.json'):
  assert (out/f.relative_to(base/'public')).read_bytes()==f.read_bytes(),str(f)
files=['index.html','sw.js','ward-release.json','assets/'+asset]
with ZipFile(proof/'Ward-web-Home-footer-only-review-overlay.zip','w',ZIP_DEFLATED) as z:
 for name in files:z.write(out/name,'public/'+name)
(proof/'home-footer-proof.json').write_text(json.dumps({'scope':'review-only','baseRevision':oldrev,'revision':newrev,'baseAssetSha1':hashlib.sha1(source).hexdigest(),'unchangedCounterSha256':hashlib.sha256((out/counter).read_bytes()).hexdigest(),'unchangedApiSha256':hashlib.sha256((base/'api/apk-download-count.mjs').read_bytes()).hexdigest(),'files':{name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in files}},indent=2)+'\n')
print('Review only:',newrev,asset,'footer=Home, program browser=Programs, preserved old assets and APK counter')
