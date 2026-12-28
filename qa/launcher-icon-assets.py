"""Verify approved launcher geometry and simulate Android OEM mask shapes (not physical launcher evidence)."""
from pathlib import Path
import hashlib,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path('launcher-proof');root.mkdir(exist_ok=True)
mobile=Path('mobile')
app=json.loads((mobile/'app.json').read_text())['expo'];a=app['android']
assert a['package']=='com.angelocaringal.wardplanner.nativepreview'
assert app['icon']=='./launcher-b-legacy.png'
assert a['adaptiveIcon']=={'foregroundImage':'./launcher-b-adaptive.png','backgroundColor':'#153650'}
pins={'launcher-b-adaptive.png':'6dc2c395c85d4d702cfdb65700a4654a4db33f70b521b8f8eeac2bc268949527','launcher-b-legacy.png':'6d985efbd7f2ac4ee6ffc25fa20d821f7652c4c061b7712b79e9219ec5482bff'}
for name,digest in pins.items():assert hashlib.sha256((mobile/name).read_bytes()).hexdigest()==digest
fg=Image.open(mobile/'launcher-b-adaptive.png').convert('RGBA');legacy=Image.open(mobile/'launcher-b-legacy.png').convert('RGBA')
assert fg.size==legacy.size==(1024,1024)
a=np.asarray(fg);b=np.asarray(legacy)
ys,xs=np.where(a[:,:,3]>10);bounds=np.array([xs.min(),ys.min(),xs.max(),ys.max()])*108/1024
assert bounds[0]>=21 and bounds[1]>=21 and bounds[2]<=87 and bounds[3]<=87,bounds
rad=np.max(np.sqrt(((xs-(1024-1)/2)*108/1024)**2+((ys-(1024-1)/2)*108/1024)**2))
assert rad<36,rad
assert (b[:,:,3]==255).all() and tuple(b[0,0,:3])==(21,54,80)
assert np.max(np.abs(a[a[:,:,3]>=250,:3].astype(int)-[245,212,146]))<=1,'essential foreground is the original gold'
bg=Image.new('RGBA',fg.size,(21,54,80,255));bg.alpha_composite(fg)
# Visible adaptive 72dp on a 108dp canvas. Compare masks on actual-size 48dp
# and enlarged 96dp, while retaining every essential painted path pixel.
cut=tuple(round(x*1024/108) for x in [18,18,90,90])
visible=bg.crop(cut).resize((288,288),Image.Resampling.LANCZOS)
mark=fg.crop(cut).resize((288,288),Image.Resampling.LANCZOS)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
board=Image.new('RGB',(540,300),(244,246,247));draw=ImageDraw.Draw(board);draw.text((12,10),'Approved B · adaptive icon mask simulation',font=font,fill='#153650')
masks={}
for name in ['Circle','Squircle','Rounded square']:
 y,x=np.mgrid[0:288,0:288];cx=cy=(288-1)/2
 if name=='Circle':inside=((x-cx)**2+(y-cy)**2)<=143.5**2
 elif name=='Squircle':inside=((np.abs(x-cx)/143.5)**4+(np.abs(y-cy)/143.5)**4)<=1
 else:
  m=Image.new('L',(288,288));ImageDraw.Draw(m).rounded_rectangle((0,0,287,287),radius=52,fill=255);inside=np.asarray(m)>0
 mask=Image.fromarray((inside*255).astype('uint8'));mark_alpha=np.asarray(mark)[:,:,3]
 assert not ((mark_alpha>20)&~inside).any(),f'Essential chapel clipped in {name}'
 icon=visible.copy();icon.putalpha(mask);masks[name]=icon
for i,(name,icon) in enumerate(masks.items()):
 x=14+i*178;draw.text((x,48),name,font=font,fill='#153650');board.paste(icon.resize((112,112),Image.Resampling.LANCZOS),(x+15,79),icon.resize((112,112),Image.Resampling.LANCZOS));draw.rectangle((x,205,x+160,286),fill='#172029');small=icon.resize((48,48),Image.Resampling.LANCZOS);board.paste(small,(x+56,221),small)
board.save(root/'launcher-mask-proof.png')
(root/'launcher-static-proof.json').write_text(json.dumps({'hashes':pins,'alphaBoundsDp':bounds.tolist(),'maxEssentialRadiusDp':float(rad),'maskShapes':list(masks),'legacyOpaqueNavy':True,'actualLauncherEvidence':False},indent=2))
print('PASS exact B foreground, no baked-in frame, safe 66dp and circle/squircle/rounded masks',bounds,rad,flush=True)
