import json, pathlib, hashlib, base64
from zipfile import ZipFile,ZIP_DEFLATED
R=pathlib.Path.cwd()/'ward-central-bikol-review'
P=R/'public'
expected={'index.html':'f51dd62381fad6b7d15914c2b203d364e5210e33','sw.js':'359f09d4a8509929be29cd69b8b742a75a30b36e','assets/index-bikol-nav-2f6b5ad5eab7.js':'9f44e35ff20fad4d4bff6eb95cad0afc39e66873','assets/apk-download-counter-5f50bc4c3a2a.js':'b12cdcccab5e82093f275cffcb9ff2ebadc70406'}
for n,sha in expected.items():assert hashlib.sha1((P/n).read_bytes()).hexdigest()==sha,n
for n in ['index.html','sw.js']:(R/('current-'+n)).write_bytes((P/n).read_bytes())
rows=json.loads(pathlib.Path('qa/ward-refresh/overlay.json').read_text())
with ZipFile('Ward-refresh-review-overlay.zip','w',ZIP_DEFLATED) as z:
 for row in rows:
  data=base64.b64decode(row['data']);assert hashlib.sha1(data).hexdigest()==row['sha'] and len(data)==row['size']
  f=R/row['file'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data);z.writestr(row['file'],data)
assert all(hashlib.sha1((P/n).read_bytes()).hexdigest()==sha for n,sha in expected.items() if n.startswith('assets/'))
