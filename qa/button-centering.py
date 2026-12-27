"""Measure vertical ink centers inside actual accessible Android button bounds.
No screenshot crops are changed; measurements are dedicated evidence for
the owner-reported top-aligned button content. Dynamic OCR-only trees are
excluded because their text boxes are not actual press targets.
"""
import pathlib,xml.etree.ElementTree as ET,re,json,os
from PIL import Image
root=pathlib.Path("screens")
labels={"New program","Share","Preview & print","Print / PDF","Conduct","Calendar","Members","Script","Agenda","Handout","Upcoming","Past","Archived","Program design","Back","Edit","Scroll","Pause","Sections","Close","Got it","Reset","Save","Download backup","Restore backup","Copy text","Share PDF"}
rows=[];seen=set()
for xml in sorted(root.glob("*.xml")):
 png=xml.with_suffix(".png")
 if not png.is_file():continue
 try:tree=ET.parse(xml)
 except ET.ParseError:continue
 with Image.open(png) as source:
  im=source.convert("RGB");w,h=im.size
  density=w/int(os.environ.get("AUDIT_WIDTH","390"))
  for n in tree.iter("node"):
   if n.get("clickable")!="true" or n.get("source")=="fresh-screenshot-ocr":continue
   label=(n.get("content-desc") or n.get("text") or "").strip()
   if label not in labels:continue
   b=list(map(int,re.findall(r"\d+",n.get("bounds",""))))
   if len(b)!=4:continue
   x,y,X,Y=b;pw,ph=X-x,Y-y
   if pw<density*32 or ph<density*38 or x<0 or y<0 or X>w or Y>h:continue
   key=(xml.stem,label,tuple(b))
   if key in seen:continue
   seen.add(key)
   # Sample inner fill from left/right padding. Dark surfaces use light ink;
   # light surfaces use dark navy/blue ink. Ignore edge pixels.
   px=im.load();margin=max(5,int(density*5))
   samples=[px[x+margin,y+ph//2],px[X-margin-1,y+ph//2],px[x+pw//2,y+margin]]
   dark=sum(sum(col)/3<130 for col in samples)>=2
   occupied=[]
   for yy in range(y+margin,Y-margin):
    count=0
    for xx in range(x+margin,X-margin):
     r,g,bb=px[xx,yy]
     if dark:
      yes=min(r,g,bb)>180 and max(r,g,bb)-min(r,g,bb)<80
     else:
      yes=r<100 and g<140 and bb<180 and bb>=r
     if yes:count+=1
    if count>=max(2,int(density*2)):occupied.append(yy)
   if not occupied:continue
   # Remove isolated edge/noise; preserve multi-line text and glyphs together.
   cy=(occupied[0]+occupied[-1]+1)/2
   offset=round((cy-(y+Y)/2)/density,2)
   rows.append({"screen":xml.stem,"label":label,"bounds":b,"content_center_dp_offset":offset,
                "height_dp":round(ph/density,2),"within_6dp":abs(offset)<=6})
(root/"button-centering.json").write_text(json.dumps(rows,indent=2))
print("Measured",len(rows),"button instances; within 6dp",sum(a["within_6dp"] for a in rows))
bad=[a for a in rows if not a["within_6dp"]]
print("Candidate center deviations requiring visual review:",bad[:25])
# This is a measurement heuristic, not a substitute for a human screenshot
# review; do not mask visual failures or claim all visible controls are proven.
