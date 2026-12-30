import pathlib,shutil,re,hashlib,json,sys
R=pathlib.Path(sys.argv[1]);B=R/'base/candidate';C=R/'candidate';bp=json.loads((R/'base/release-proof.json').read_text())
old=bp['revision'];new='ward-refresh-20261230-compact-header-review-19'
assert old=='ward-refresh-20261230-paper-type-release16-18'
# Integrated release proof contains SHA1+SHA256 or strings; verify exact bytes against recorded format.
for f,h in bp['files'].items():
 b=(B/f).read_bytes()
 if isinstance(h,str):
  assert (hashlib.sha1 if len(h)==40 else hashlib.sha256)(b).hexdigest()==h,f
 else:
  for k,v in h.items():
   if k.lower() in ['sha1','sha256']:assert getattr(hashlib,k.lower())(b).hexdigest()==v,f
shutil.copytree(B,C)
A='index-paper-type-91030ef5c0cc.js'
assert hashlib.sha256((B/'assets'/A).read_bytes()).hexdigest()=='3e7f0503a3abcaeb27f478f598220025610f75eb1430f7218f33eba50a851880'
s=(B/'assets'/A).read_text();start=s.index('async function wardPaperPdf(doc){');end=s.index('\nfunction cl({doc:e})',start)
q=s[start:end]
def once(v,a,b):
 assert v.count(a)==1,(a,v.count(a));return v.replace(a,b)
# Keep the existing body writer, pagination, non-Latin fallback, and legacy branch byte-for-byte.
for a,b in [
 ('const sizes=small?[9.5,15,9.5]:[10.5,20,10.5]','const sizes=small?[9,12.5,9]:[9,16,9]'),
 ('return pos+6;','return pos+4;'),
 ('top=write(info.ward,19,','top=write(info.ward,16,'),
 ('return write(info.stake,10.5,','return write(info.stake,9.5,'),
 ('function writeMeta(left,top,width,align,size=16)','function writeMeta(left,top,width,align,size=14)'),
 ('return write(info.details,10.5,','return write(info.details,9.5,'),
 ('const markWidth=images[0]?64:0;drawMark(margin,top-10,48);','const markWidth=images[0]?54:0;drawMark(margin,top-8,40);'),
 ('h=writeUnit(margin+markWidth,h+5,bodyWidth-markWidth,"left");','h=writeUnit(margin+markWidth,h+3,bodyWidth-markWidth,"left");'),
 ('top=Math.max(h,top+(images[0]?68:0))+10;','top=Math.max(h,top+(images[0]?57:0))+7;'),
 ('const half=(bodyWidth-gap)/2,markWidth=images[0]?42:0;drawMark(margin,top-10,32);','const half=(bodyWidth-gap)/2,markWidth=images[0]?36:0;drawMark(margin,top-8,27);'),
 ('left=writeUnit(margin+markWidth,left+5,half-markWidth,"left");','left=writeUnit(margin+markWidth,left+3,half-markWidth,"left");'),
 ('const right=writeMeta(margin+half+gap,top+7,half,"right",15);','const right=writeMeta(margin+half+gap,top+5,half,"right",13);'),
 ('top=Math.max(left,right)+12;','top=Math.max(left,right)+9;'),
 ('top=writeMeta(margin,top,bodyWidth,"center",22)+6;','top=writeMeta(margin,top,bodyWidth,"center",18.5)+4;'),
 ('top+=17;','top+=12;'),
 ('const half=(bodyWidth-gap)/2,markWidth=images[0]?42:0;drawMark(margin+half+gap,top-8,32);','const half=(bodyWidth-gap)/2,markWidth=images[0]?36:0;drawMark(margin+half+gap,top-7,27);'),
 ('b=writeUnit(margin+half+gap+markWidth,top+6,half-markWidth,"left");top=Math.max(a,b)+10','b=writeUnit(margin+half+gap+markWidth,top+4,half-markWidth,"left");top=Math.max(a,b)+7'),
 ('top+=drawMark(W/2-19,top,38)+9;','top+=drawMark(W/2-16,top,32)+6;'),
 ('top+=drawMark(W/2-25,top-10,50)+12;','top+=drawMark(W/2-20,top-8,40)+8;'),
 ('top+=drawMark(W/2-19,top,38)+8;','top+=drawMark(W/2-16,top,32)+6;'),
 ('top=writeUnit(margin,top+8,bodyWidth,"center");','top=writeUnit(margin,top+6,bodyWidth,"center");'),
 ('top+=drawMark(W/2-19,top,38)+10;','top+=drawMark(W/2-16,top,32)+7;'),
 ('top=writeMeta(margin,top+8,bodyWidth,"center");','top=writeMeta(margin,top+6,bodyWidth,"center");'),
 ('return top+14;','return top+(style.header?11:14);'),
]:q=once(q,a,b)
s=s[:start]+q+s[end:]
# Main module and exact dynamic graph must be retargeted together so downloaded PDF never mounts stale main.
chunks=['jspdf','html2canvas','index-es','purify']
oldchunks=[x+'-paper-type-91030ef5c0cc.js' for x in chunks];cb={n:(B/'assets'/n).read_bytes() for n in oldchunks};seed=hashlib.sha256(s.encode()+b''.join(cb.values())).hexdigest()[:12]
app='index-compact-header-'+seed+'.js';ren={A:app,**{n:x+'-compact-header-'+seed+'.js' for n,x in zip(oldchunks,chunks)}}
def ret(v):
 for a,b in ren.items():v=v.replace(a,b)
 return v
(C/'assets'/app).write_text(ret(s))
for a,b in cb.items():(C/'assets'/ren[a]).write_text(ret(b.decode()))
css='''/* Compact A-E paper headings only; body, frame, old Original and glyph choice unchanged. */
.ward-paper-modern .paper-heading{margin-bottom:12px;padding-bottom:9px}
.ward-paper-modern .paper-heading .churchSymbol{width:42px;height:42px;margin-bottom:6px}
.ward-paper-modern .paper-heading .churchSymbol:not(.neutral-mark){height:56px}
.ward-paper-modern .paper-heading-2 .churchSymbol{flex-basis:42px;margin:0}
.ward-paper-modern .paper-head-horizontal{gap:12px}
.ward-paper-modern .paper-church-name{margin-bottom:5px}
.ward-paper-modern .paper-church-line{font-size:clamp(10.5px,1.4vw,12.5px);line-height:1.24}
.ward-paper-modern .paper-church-line.line-2{font-size:clamp(18px,2.5vw,25px);line-height:1.2;margin:1px 0}
.ward-paper-modern .paper-ward-name{font-size:clamp(19px,3.3vw,29px);line-height:1.16;margin:2px 0}
.ward-paper-modern .paper-actual-title{font-size:clamp(17px,2.5vw,21px);line-height:1.2;margin:6px 0 3px}
.ward-paper-modern .paper-stake-name,.ward-paper-modern .paper-date-meta{font-size:12px;line-height:1.35}
.ward-paper-modern .paper-heading hr{margin:6px auto}
.ward-paper-modern .paper-heading-3 .churchSymbol{margin:8px auto 3px}
.ward-paper-modern .paper-heading-2 .paper-meta-block{margin-top:9px;padding-top:5px}
.ward-paper-modern .paper-head-split,.ward-paper-modern .paper-head-first{gap:10px}
.ward-paper-modern .paper-heading-4 .paper-meta-block{padding-left:9px}
.ward-paper-modern .paper-heading-4 .paper-head-horizontal,.ward-paper-modern .paper-head-unitwide{gap:6px}
.ward-paper-modern .paper-heading-4 .churchSymbol,.ward-paper-modern .paper-heading-5 .churchSymbol{flex-basis:34px;width:34px;max-height:50px;margin:0}
.ward-paper-modern .paper-heading-4 .paper-church-line.line-2,.ward-paper-modern .paper-heading-5 .paper-church-line.line-2{font-size:clamp(15.5px,2.1vw,20px)}
.ward-paper-modern .paper-heading-4 .paper-ward-name,.ward-paper-modern .paper-heading-5 .paper-ward-name{font-size:clamp(17px,2.5vw,22px)}
.ward-paper-modern .paper-heading-5 .paper-actual-title{font-size:clamp(20px,3vw,30px)}
.ward-paper-modern .paper-heading-5 hr{margin:6px auto}
@container ward-paper (max-width:470px){
 .ward-paper-modern .paper-heading-4 .paper-meta-block{padding-left:0;margin-top:9px;padding-top:5px}
 .ward-paper-modern .paper-heading-4 .paper-head-horizontal,.ward-paper-modern .paper-head-unitwide{gap:4px}
}
@media print{
 .ward-paper-modern .paper-heading{margin-bottom:9pt;padding-bottom:6pt}
 .ward-paper-modern .paper-church-line{font-size:9pt}
 .ward-paper-modern .paper-church-line.line-2{font-size:16pt}
 .ward-paper-modern .paper-heading-4 .paper-church-line.line-2,.ward-paper-modern .paper-heading-5 .paper-church-line.line-2{font-size:12.5pt}
 .ward-paper-modern .paper-ward-name{font-size:16pt}
 .ward-paper-modern .paper-heading-4 .paper-ward-name,.ward-paper-modern .paper-heading-5 .paper-ward-name{font-size:14pt}
 .ward-paper-modern .paper-actual-title{font-size:14pt}
 .ward-paper-modern .paper-heading-5 .paper-actual-title{font-size:18.5pt}
 .ward-paper-modern .paper-date-meta,.ward-paper-modern .paper-stake-name{font-size:9.5pt}
 .ward-paper-modern.half .paper-heading-4 .paper-meta-block{padding-left:0}
}'''
cssname='ward-compact-header-'+hashlib.sha256(css.encode()).hexdigest()[:12]+'.css';(C/'assets'/cssname).write_text(css)
idx=ret((B/'index.html').read_text().replace(old,new));assert idx.count('</html>')==1
(C/'index.html').write_text(idx.replace('</html>','<link rel="stylesheet" href="/assets/'+cssname+'">\n</html>'))
sw=ret((B/'sw.js').read_text().replace(old,new));m=re.search(r'const assets=(\[.*?\])\n',sw);assert m
a=json.loads(m.group(1));a.append('/assets/'+cssname);assert len(set(a))==len(a);assert all((C/n.lstrip('/')).is_file() for n in a if n!='/')
(C/'sw.js').write_text(sw[:m.start(1)]+json.dumps(a,separators=(',',':'))+sw[m.end(1):])
(C/'ward-release.json').write_text(json.dumps({'revision':new})+'\n')
for f in B.rglob('*'):
 if f.is_file() and f.relative_to(B).as_posix() not in ['index.html','sw.js','ward-release.json']:assert (C/f.relative_to(B)).read_bytes()==f.read_bytes(),f
changed=['index.html','sw.js','ward-release.json','assets/'+app,'assets/'+cssname]+['assets/'+ren[n] for n in oldchunks]
(R/'compact-header-proof.json').write_text(json.dumps({'base':old,'revision':new,'app':app,'style':cssname,'changed':{f:hashlib.sha256((C/f).read_bytes()).hexdigest() for f in changed},'files':{f.relative_to(C).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in C.rglob('*') if f.is_file()}},indent=2))
