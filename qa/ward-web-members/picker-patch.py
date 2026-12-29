"""Optional isolated web review overlay; apply only after the Members-page overlay."""
import json,hashlib,sys,re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from shutil import copy2
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();source=Path(__file__).resolve().parent
out.mkdir(parents=True,exist_ok=True)
old_revision='ward-refresh-20261229-members-1';revision='ward-refresh-20261229-member-picker-1'
assert json.loads((root/'ward-release.json').read_text())['revision']==old_revision
old=re.search(r'<script type="module" crossorigin src="/assets/(index-members-[a-f0-9]+\.js)"', (root/'index.html').read_text()).group(1)
def once(s,before,after):
 assert s.count(before)==1, (before,s.count(before))
 return s.replace(before,after,1)
s=(root/'assets'/old).read_text()
s=once(s,'function ne({data:t}){let[wpEditorReturn', (source/'member-picker.js').read_text()+'\nfunction ne({data:t}){let[wpEditorReturn')
s=once(s,'function st(e,t,r,i=`text`,a=()=>{}){let o={value:e[t]??(t===`duration`?`60`:``),onChange:n=>{e[t]=n.target.value,a(),P()}};return n.jsxs', 'const wpSavedMemberNames=t.members||[];function st(e,t,r,i=`text`,a=()=>{}){let o={value:e[t]??(t===`duration`?`60`:``),onChange:n=>{e[t]=n.target.value,a(),P()}};if(t===`name`||e===I?.roles)return n.jsx(wpMemberNameField,{label:F(r),value:o.value,onValue:value=>{e[t]=value,a(),P()},names:wpSavedMemberNames,text:F});return n.jsxs')
s=once(s,'list:t===`name`||e===I?.roles?`members`:void 0,','')
s=once(s,'n.jsx(`datalist`,{id:`members`,children:t.members?.map(e=>n.jsx(`option`,{value:e},e))}),','')
assert s.count('n.jsx(wpMemberNameField')==1
hash256=lambda x:hashlib.sha256(x).hexdigest()
asset='index-member-picker-'+hash256(s.encode())[:12]+'.js';(root/'assets'/asset).write_text(s)
css=(source/'member-picker.css').read_bytes();cssname='ward-member-picker-'+hash256(css)[:12]+'.css';(root/'assets'/cssname).write_bytes(css)
for f in [root/'index.html',root/'sw.js']:
 content=once(once(f.read_text(),old,asset),old_revision,revision)
 if f.name=='index.html':
  content=once(content,'<div id="root"></div>','<link rel="stylesheet" href="/assets/'+cssname+'">\n<div id="root"></div>')
 else:content=once(content,'const assets=[','const assets=["/assets/'+cssname+'",')
 f.write_text(content)
(root/'ward-release.json').write_text(json.dumps({'revision':revision})+'\n')
names=['index.html','sw.js','ward-release.json','assets/'+asset,'assets/'+cssname]
with ZipFile(out/'Ward-web-member-picker-review-overlay.zip','w',ZIP_DEFLATED) as z:
 for name in names:z.write(root/name,'public/'+name)
(out/'picker-proof.json').write_text(json.dumps({'scope':'review-only','baseRevision':old_revision,'candidateRevision':revision,'files':[{'path':'public/'+x,'sha1':hashlib.sha1((root/x).read_bytes()).hexdigest()} for x in names]},indent=2)+'\n')
print('Prepared',asset,cssname)
