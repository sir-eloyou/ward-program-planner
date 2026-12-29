from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path("proof")
rows=[("LOCAL PHONE","local-390.png"),("SHARED PHONE · FULLSCREEN","shared-390-fullscreen.png"),("SHARED PHONE · ZOOM","shared-390-zoom.png"),("LOCAL TABLET · FULLSCREEN","local-768-fullscreen.png"),("SHARED TABLET · DARK","shared-768-fullscreen.png"),("SHARED DESKTOP","shared-1366-fullscreen.png")]
W,H=1500,1650
im=Image.new("RGB",(W,H),"#e8edf2");draw=ImageDraw.Draw(im)
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
body=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",17)
draw.text((32,24),"Ward Planner — actual web review",fill="#173651",font=font)
draw.text((32,65),"Verified hymn links · Whole-paper fullscreen · Touch and desktop zoom",fill="#274961",font=body)
for n,(label,name) in enumerate(rows):
 col,row=n%3,n//3;x=24+col*490;y=111+row*910
 draw.rounded_rectangle((x,y,x+470,y+(890 if row==0 else 620)),radius=20,fill="white",outline="#b7c9d7",width=2)
 draw.text((x+14,y+14),label,fill="#173651",font=body)
 picture=Image.open(root/name).convert("RGB");picture.thumbnail((446,833 if row==0 else 565),Image.Resampling.LANCZOS)
 im.paste(picture,(x+(470-picture.width)//2,y+48))
im.save(root/"handout-actual-review.jpg",quality=90,optimize=True)
