"""Check the four vector edges of every downloaded PDF, not just the HTML."""
from pathlib import Path
import os, fitz
root=Path(os.environ.get("PROOF_DIR","/tmp/ward-border-choice-proof"))
for frame in range(12):
 p=root/f"frame-{frame}.pdf"
 with fitz.open(p) as doc:
  assert len(doc)>0, p
  for page in doc:
   w,h=page.rect.width,page.rect.height
   frames=[d for d in page.get_drawings() if d["rect"].x0<=24 and d["rect"].y0<=24 and d["rect"].x1>=w-24 and d["rect"].y1>=h-24]
   assert frames, (p,page.number,"missing enclosing vector border")
print("PASS all 12 downloaded PDFs have four enclosing vector edges")
