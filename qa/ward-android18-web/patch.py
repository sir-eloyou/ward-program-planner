import pathlib,shutil,re,json,hashlib,sys
R=pathlib.Path(sys.argv[1]);B=R/'base/candidate';C=R/'candidate';proof=json.loads((R/'base/analytics-release-proof.json').read_text())
old=proof['revision'];new='ward-refresh-20261230-android18-22';assert old=='ward-refresh-20261230-program-tabs-analytics-21'
files=lambda root:{f.relative_to(root).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in root.rglob('*') if f.is_file()}
assert files(B)==proof['files']
manifest=(R/'manifest18.json').read_bytes();assert hashlib.sha256(manifest).hexdigest()=='934af84bd33ff8ebe4a7ed2a0d6e4bd8315ee789d453514221aab6a5ac251a31'
m=json.loads(manifest);assert m['package']=='com.angelocaringal.wardplanner.nativepreview' and m['versionName']=='0.2.18' and m['versionCode']==21 and m['tag']=='v0.2.18-rn-preview.1'
assert m['signerSha256']=='fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c'
assert m['apk']['sha256']=='aa95d4fcdfbaec44d2905a9cac994879cd4cd25b74ae435059ae81d333a7b790' and m['apk']['size']==67372323
assert m['apk']['url']=='https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.2.18-rn-preview.1/Ward-Planner-React-Native.apk'
count=json.loads((R/'count.json').read_text());assert count['status']=='ok' and count['scope']=='public-primary-apk-downloads' and count['totalDownloads']>=362
shutil.copytree(B,C)
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
counter='apk-download-counter-a90bb4f99cbc.js';s=(B/'assets'/counter).read_text()
s=once(s,'priorTags=["v0.2.15-rn-preview.1"','priorTags=["v0.2.16-rn-preview.1","v0.2.15-rn-preview.1"')
s=once(s,'publishedTag="v0.2.16-rn-preview.1",publishedBytes=67363299','publishedTag="v0.2.18-rn-preview.1",publishedBytes=67372323')
s=once(s,'const aliasName="Ward-Planner-v0.2.16.apk"','const aliasName="Ward-Planner-v0.2.18.apk"')
s=once(s,'const snapshot={status:"stale",totalDownloads:352,checkedAt:"2026-12-30T01:27:38.882Z"}','const snapshot={status:"stale",totalDownloads:'+str(count['totalDownloads'])+',checkedAt:'+json.dumps(count['checkedAt'])+'}')
assert 'v0.2.17-rn-preview.1' not in s
newcounter='apk-download-counter-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js';(C/'assets'/newcounter).write_text(s)
banner='ward-android-banner-732d8168f782.js';s=(B/'assets'/banner).read_text()
for a,b in [('paper16:"New handout designs, typography, borders and icons."','paper16:"New handout designs, typography, borders and icons.",paper18:"Simpler Script and Program tabs, fullscreen reading and compact paper headers."'),('paper16:"Mga bagong disenyo ng handout, tipo ng teksto, bordura at icon."','paper16:"Mga bagong disenyo ng handout, tipo ng teksto, bordura at icon.",paper18:"Mas simpleng Iskrip at Programa, fullscreen na pagbasa at compact na heading."'),('paper16:"Bag-ong mga disenyo sa handout, tipo sa teksto, bordura ug icon."','paper16:"Bag-ong mga disenyo sa handout, tipo sa teksto, bordura ug icon.",paper18:"Mas sayon nga Iskrip ug Programa, fullscreen nga pagbasa ug compact nga heading."'),('meta.version==="v0.2.16"?w.paper16:w.changes','meta.version==="v0.2.18"?w.paper18:meta.version==="v0.2.16"?w.paper16:w.changes')]:s=once(s,a,b)
newbanner='ward-android-banner-'+hashlib.sha256(s.encode()).hexdigest()[:12]+'.js';(C/'assets'/newbanner).write_text(s)
for f in ['index.html','sw.js']:
 s=(B/f).read_text().replace(old,new);s=once(s,counter,newcounter);s=once(s,banner,newbanner);(C/f).write_text(s)
(C/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
after=files(C);before=proof['files'];assert set(before)<=set(after)
assert {n for n in before if before[n]!=after[n]}=={'index.html','sw.js','ward-release.json'}
assert set(after)-set(before)=={'assets/'+newcounter,'assets/'+newbanner}
assert 'name="ward-analytics-mode" content="live"' in (C/'index.html').read_text()
assert 'index-analytics-f78818e0e830.js' in (C/'index.html').read_text()
assert 'ward-script-fullscreen-87640fd1aad2.js' in (C/'index.html').read_text()
assert 'ward-analytics-a21c52f690c4.js' in (C/'index.html').read_text()
(R/'android18-web-proof.json').write_text(json.dumps({'base':old,'revision':new,'androidTag':m['tag'],'androidSha':m['apk']['sha256'],'androidBytes':m['apk']['size'],'manifestSha':hashlib.sha256(manifest).hexdigest(),'count':count,'counter':newcounter,'banner':newbanner,'files':after,'changed':{n:after[n] for n in after if before.get(n)!=after[n]}},indent=2)+'\n')
print('PASS exact .18 public manifest, preserved active analytics and all current source assets, cumulative floor',count['totalDownloads'],newcounter,newbanner)
