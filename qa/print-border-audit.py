import fitz, pathlib, re, json, math, sys
root=pathlib.Path(__file__).resolve().parent.parent
files=sorted((root/"border-evidence").glob("*.pdf"))
if len(files)!=384: raise SystemExit(f"Expected 384 PDFs, got {len(files)}")
mm=72/25.4
fail=[];pages=0
for f in files:
    frame,size,layout,bg,count,header=f.stem.split("-")
    count=int(count); doc=fitz.open(f)
    if f"ROW-{count-1:03d}" not in "".join(p.get_text() for p in doc):
        fail.append({"file":f.name,"reason":"missing final row"})
    for p in doc:
        pages+=1
        w,h=p.rect.width,p.rect.height
        pix=p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False)
        data=pix.samples;stride=pix.stride;scale=1.5
        def colored(x,y):
            x=int(x*scale);y=int(y*scale)
            if x<0 or y<0 or x>=pix.width or y>=pix.height:return False
            n=y*stride+x*pix.n
            r,g,b=data[n:n+3]
            target=(163,123,54) if frame=='6' else (41,78,99)
            return abs(r-target[0])+abs(g-target[1])+abs(b-target[2])<72
        # The SVG frame is inset from the 10 mm page margin by 2 mm,
        # and its outer rectangle is another 1% inside the SVG.
        left=12*mm;top=12*mm;aw=w-24*mm;ah=h-24*mm
        gap=aw*.03 if layout=="half" else 0
        cw=(aw-gap)/2 if layout=="half" else aw
        for i in range(2 if layout=="half" else 1):
            x0=left+i*(cw+gap)+cw*.01; x1=left+i*(cw+gap)+cw*.99
            y0=top+ah*.01; y1=top+ah*.99
            def coverage(horizontal,center,lo,hi):
                best=0
                for shift in range(-12,13):
                    q=center+shift/2
                    hits=total=0
                    for k in range(1,100):
                        t=lo+(hi-lo)*k/100
                        hits+=colored(t,q) if horizontal else colored(q,t)
                        total+=1
                    best=max(best,hits/total)
                return round(best,2)
            sides={"top":coverage(True,y0,x0,x1),"bottom":coverage(True,y1,x0,x1),
                   "left":coverage(False,x0,y0,y1),"right":coverage(False,x1,y0,y1)}
            required = [sides['top'],sides['bottom']] if frame in ('6','9') else list(sides.values())
            if min(required)<.78:
                fail.append({"file":f.name,"page":p.number+1,"copy":i+1,"coverage":sides})
    doc.close()
report={"pdfs":len(files),"pages":pages,"failures":len(fail),"examples":fail[:40]}
(root/"border-evidence"/"report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if fail:sys.exit(1)
