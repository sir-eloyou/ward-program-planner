import glob, os, fitz
files=sorted(glob.glob(os.environ.get("WARD_PDF_PROOF","/tmp/ward-native-frame-proof")+"/*.pdf"))
assert len(files)==48, len(files)
for fn in files:
 size,half,frame=os.path.basename(fn)[:-4].split("-")
 with fitz.open(fn) as doc:
  assert len(doc)==1,(fn,len(doc))
  page=doc[0]; w,h=page.rect.width,page.rect.height
  drawings=page.get_drawings()
  borders=[d["rect"] for d in drawings if d.get("color") and d["rect"].height>h*.8 and d["rect"].width>w*(.35 if half=="1" else .8)]
  assert len(borders)>=(2 if half=="1" else 1),(fn,borders)
  assert all(r.y0<h*.1 and r.y1>h*.9 for r in borders),(fn,borders)
  assert "Closing prayer" in page.get_text(),fn
  if int(frame) in [0,3,4,5,7,8,11]:
   # Actual small vector strokes must be present near the bottom corners,
   # not at the end of the short article in the upper part of the page.
   corners=[d["rect"] for d in drawings if d.get("color") or d.get("fill")]
   assert any(r.y0>h-70 and r.y1<h-25 and r.width<45 and r.height<45 for r in corners),(fn,"missing bottom ornament")
print("PASS",len(files),"printed PDFs, four edges and bottom ornaments")
