from pathlib import Path
import sys,hashlib,json,re
from zipfile import ZipFile,ZIP_DEFLATED
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();source=Path(__file__).resolve().parent
out.mkdir(parents=True,exist_ok=True)
old_rev='ward-refresh-20261229-member-picker-1';new_rev='ward-refresh-20261229-cumulative-downloads-1'
old='apk-download-counter-19fa464cfd0a.js'
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b,1)
assert json.loads((root/'ward-release.json').read_text())['revision']==old_rev
s=(root/'assets'/old).read_text()
snapshot=json.loads((source/'snapshot.json').read_text())
total=sum(a['downloads'] for a in snapshot['assets'])
s=once(s,'let result=null, requested=false;', (source/'client-state.js').read_text().replace('__BASELINE_TOTAL__',str(total)).replace('__BASELINE_TIME__',json.dumps(snapshot['checkedAt'])))
s=once(s,'((priorTags.includes(pieces[0])||pieces[0]===publishedTag)&&pieces[1]==="Ward-Planner-"+pieces[0].split("-rn-preview.")[0]+".apk")','(pieces[1]==="Ward-Planner-"+pieces[0].split("-rn-preview.")[0]+".apk")')
s=once(s,'row.title="GitHub total APK downloads include repeats, not unique installers.";','row.title="Total GitHub public APK downloads across app versions; includes repeats, not unique installers.";')
start=s.index('  const entry=result?.counts?.find(');end=s.index('\n  const one=',start)
s=s[:start]+'''  const value=result?new Intl.NumberFormat().format(result.totalDownloads)+(result.totalDownloads===1?" total download":" total downloads")+(result.status==="stale"?" (last known)":""):"Checking downloads…";
  const note="All versions · Includes repeats.";'''+s[end:]
start=s.index('  if(!requested){');end=s.index('\n }\n const start=',start)
s=s[:start]+'''  if(!requested){requested=true;requestCount();}
'''+s[end:]
s=once(s,'if(document.readyState==="loading")','window.addEventListener("online",()=>{if(requested)requestCount();});\n if(document.readyState==="loading")')
new='apk-download-counter-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js';(root/'assets'/new).write_text(s)
for f in [root/'index.html',root/'sw.js']:
 f.write_text(once(once(f.read_text(),old,new),old_rev,new_rev))
(root/'ward-release.json').write_text(json.dumps({'revision':new_rev})+'\n')
api=out/'api';api.mkdir(exist_ok=True)
(api/'apk-download-count.mjs').write_text(once((source/'apk-download-count.mjs').read_text(),'__VERIFIED_SNAPSHOT__',json.dumps(snapshot,separators=(',',':'))))
files=['index.html','sw.js','ward-release.json','assets/'+new]
assert (root/'assets'/old).exists()
with ZipFile(out/'Ward-web-cumulative-downloads-review-overlay.zip','w',ZIP_DEFLATED) as z:
 for name in files:z.write(root/name,'public/'+name)
 z.write(api/'apk-download-count.mjs','api/apk-download-count.mjs')
(out/'cumulative-proof.json').write_text(json.dumps({'revision':new_rev,'baseRevision':old_rev,'snapshot':snapshot,'total':total,'files':{**{'public/'+n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in files},'api/apk-download-count.mjs':hashlib.sha256((api/'apk-download-count.mjs').read_bytes()).hexdigest()}},indent=2))
