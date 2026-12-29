from pathlib import Path
import hashlib,json,sys,shutil
base,out,proof=map(Path,sys.argv[1:]);proof.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parent
oldrev="ward-refresh-20261230-handout-12";newrev="ward-refresh-20261230-android-banner-13"
assert json.loads((base/"ward-release.json").read_text())=={"revision":oldrev}
assert hashlib.sha256((base/"assets/index-handout-37c9e828c3b6.js").read_bytes()).hexdigest()=="37c9e828c3b6c3b91dabb53fc16140193b5e3a5f42eeeeaefb15d2abcc7c41b1"
assert hashlib.sha256((base/"index.html").read_bytes()).hexdigest()=="6aac4a707774f663218e533abefd4f716fca80db8b73b0f9ac07989084af6bb3"
assert hashlib.sha256((base/"sw.js").read_bytes()).hexdigest()=="5f99e0529202401cc7aa00ab192ee1a5c668cbf64e554decd04480dcd184fce2"
counter="apk-download-counter-bb81d6fa0415.js"
assert 'publishedTag="v0.2.14-rn-preview.1",publishedBytes=67096611' in (base/"assets"/counter).read_text()
shutil.copytree(base,out)
def once(s,a,b):assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
script=(root/"banner.js").read_bytes();css=(root/"banner.css").read_bytes()
scriptname="ward-android-banner-"+hashlib.sha256(script).hexdigest()[:12]+".js"
cssname="ward-android-banner-"+hashlib.sha256(css).hexdigest()[:12]+".css"
(out/"assets"/scriptname).write_bytes(script);(out/"assets"/cssname).write_bytes(css)
idx=(base/"index.html").read_text()
idx=once(idx,oldrev,newrev)
idx=once(idx,'<script defer src="/assets/'+counter+'"></script>','<script defer src="/assets/'+counter+'"></script>\n<link rel="stylesheet" href="/assets/'+cssname+'">\n<script defer src="/assets/'+scriptname+'"></script>')
(out/"index.html").write_text(idx)
sw=once((base/"sw.js").read_text(),oldrev,newrev)
sw=once(sw,'"/assets/'+counter+'"','"/assets/'+counter+'","/assets/'+scriptname+'","/assets/'+cssname+'"')
(out/"sw.js").write_text(sw)
(out/"ward-release.json").write_text(json.dumps({"revision":newrev})+"\n")
changed=["index.html","sw.js","ward-release.json","assets/"+scriptname,"assets/"+cssname]
for f in base.rglob("*"):
 if f.is_file() and str(f.relative_to(base)) not in changed:assert (out/f.relative_to(base)).read_bytes()==f.read_bytes(),f
details={"base":oldrev,"revision":newrev,"script":scriptname,"style":cssname,"sourceMetadata":counter,"apkCounterUnchanged":True,"handoutAppUnchanged":True,"files":{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in changed}}
(proof/"banner-proof.json").write_text(json.dumps(details,indent=2)+"\n")
print(json.dumps(details,indent=2))
