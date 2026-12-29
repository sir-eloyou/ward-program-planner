from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
r=Path("proof")
title=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",32)
label=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",17)
def insert(im,path,x,y,w,h):
 pic=Image.open(r/path).convert("RGB");pic.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(pic,(x+(w-pic.width)//2,y))
im=Image.new("RGB",(1600,1130),"#e8eef2");d=ImageDraw.Draw(im);d.text((30,23),"Ward Planner — Android release banner",font=title,fill="#173651");d.text((30,68),"Actual responsive browser review • verified v0.2.14 metadata • not yet deployed",font=small,fill="#526779")
for x,w,tag,labelText in [(27,380,"390","PHONE · 390"),(429,530,"768","TABLET · 768"),(981,592,"1366","DESKTOP · 1366")]:
 d.rounded_rectangle((x,112,x+w,1100),18,fill="#fff",outline="#c5d3dc",width=2);d.text((x+15,130),labelText,font=label,fill="#173651")
 insert(im,f"home-{tag}-light.png",x+10,165,w-20,700)
 d.text((x+15,876),"BANNER DETAIL",font=small,fill="#173651")
 insert(im,f"banner-{tag}-light.png",x+10,910,w-20,176)
im.save(r/"banner-actual-responsive.jpg",quality=94,optimize=True)
im=Image.new("RGB",(1100,950),"#e8eef2");d=ImageDraw.Draw(im);d.text((30,23),"Android update guide — expanded",font=title,fill="#173651");d.text((30,68),"Actual app browser captures • Light and dark • official download and safety instructions",font=small,fill="#526779")
for x,theme in [(25,"light"),(560,"dark")]:
 d.rounded_rectangle((x,112,x+515,921),18,fill="#fff",outline="#c5d3dc",width=2);d.text((x+15,129),theme.upper(),font=label,fill="#173651")
 insert(im,f"guide-390-{theme}.png",x+13,167,489,737)
im.save(r/"banner-actual-guide.jpg",quality=94,optimize=True)
