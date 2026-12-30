import base64,gzip,json,pathlib,threading,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
from PIL import Image,ImageOps,ImageDraw,ImageFont
P=pathlib.Path.cwd()/'font-design';APP=pathlib.Path.cwd()/'base/candidate'
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(APP),**kw)
 def log_message(self,*a):pass
 def translate_path(self,path):
  q=path.split('?')[0]
  if q.startswith('/font-design/'):
   f=P/q.split('/')[-1]
   if f.suffix=='.ttf' and f.exists():return str(f)
  return super().translate_path(path)
server=ThreadingHTTPServer(('127.0.0.1',8897),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
origin='http://127.0.0.1:8897'
doc={'l':0,'title':'Sacrament Meeting','meta':'Maple Valley Ward · Example Stake · Sunday, 3 January 2027 · 09:00','script':False,'paperInfo':{'ward':'Maple Valley Ward','stake':'Cedar Mountain Example Stake','details':'Sunday, 3 January 2027 · 09:00'},'paperStyle':{'frame':7,'mark':1,'header':1,'columns':1,'typography':0},'rows':[['Presiding','Bishop José Reyes'],['Opening hymn','Hymn 2 · The Spirit of God'],['Opening prayer','Sister María Peña'],['Announcements','Mga pahibalo · Mga anunsyo'],['Speaker','Brother Daniel Santos'],['Closing hymn','Hymn 88 · Great God, Attend While Zion Sings'],['Closing prayer','Sister Ana Luz']]}
link=origin+'/#program-v1='+base64.urlsafe_b64encode(gzip.compress(json.dumps(doc,ensure_ascii=False).encode())).decode().rstrip('=')
variants=[
 ('4 · Elegant Garamond','cormorantgaramond','Cormorant Garamond',600,500,'Source Sans 3 Variable',400,'Elegant display serif · readable sans-serif body'),
 ('5 · Classic Baskerville','librebaskerville','Libre Baskerville',700,400,'Libre Baskerville',400,'Traditional serif · generous readable letterforms'),
 ('6 · Geometric Montserrat','montserrat','Montserrat',700,500,'Montserrat',400,'Clean contemporary sans-serif · bold structure'),
]
proof=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox'])
 for label,slug,family,weight,outer,body,bw,caption in variants:
  c=browser.new_context(viewport={'width':390,'height':1050},device_scale_factor=1,service_workers='block',reduced_motion='reduce')
  c.route(re.compile(r'^https?://(?!127\.0\.0\.1:8897(?:/|$))'),lambda r:r.abort())
  p=c.new_page();p.goto(link);a=p.locator('article.sharedPaper');expect(a).to_be_visible(timeout=30000)
  if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
  expect(p.locator('.planner-advisory')).to_have_count(0)
  css=f"""
  @font-face{{font-family:'{family}';src:url('/font-design/{slug}.ttf') format('truetype');font-weight:{300 if slug=='cormorantgaramond' else 400 if slug=='librebaskerville' else 100} {700 if slug!='montserrat' else 900};font-style:normal;font-display:block}}
  .ward-paper-modern .paper-heading .paper-church-line{{font-family:'{family}',serif!important;font-weight:{outer}!important}}
  .ward-paper-modern .paper-heading .paper-church-line.line-2,.ward-paper-modern .paper-heading .paper-ward-name,.ward-paper-modern .paper-heading .paper-actual-title{{font-family:'{family}',serif!important;font-weight:{weight}!important}}
  .ward-paper-modern .paper-heading .paper-date-meta,.ward-paper-modern .paper-heading .paper-stake-name,.ward-paper-modern .ward-paper-body,.ward-paper-modern .ward-paper-body section,.ward-paper-modern .ward-paper-body section div{{font-family:'{body}',sans-serif!important;font-weight:{bw}!important}}
  .ward-paper-modern .ward-paper-body b{{font-family:'{body}',sans-serif!important;font-weight:700!important}}
  """
  p.add_style_tag(content=css);p.evaluate('document.fonts.ready')
  assert p.evaluate("(family)=>document.fonts.check('600 20px '+JSON.stringify(family))",family)
  for media in ('screen','print'):
   p.emulate_media(media=media)
   assert family in a.locator('.paper-church-line.line-2').evaluate('(el)=>getComputedStyle(el).fontFamily')
   assert a.locator('.paper-church-line.line-2').evaluate('(el)=>getComputedStyle(el).fontWeight')==str(weight)
   assert body in a.locator('.ward-paper-body').evaluate('(el)=>getComputedStyle(el).fontFamily')
  p.emulate_media(media='screen');a.screenshot(path=str(P/(slug+'-actual-preview.png')))
  p.emulate_media(media='print');p.pdf(path=str(P/(slug+'-actual-print.pdf')),format='A4',print_background=True,prefer_css_page_size=True)
  proof.append({'label':label,'font':family,'headingWeight':weight,'bodyFont':body,'bodyWeight':bw,'previewAndPrintComputedFontsMatch':True,'designOnly':True})
  c.close();print('PASS actual local paper preview and print fonts',family,weight,body,bw)
 browser.close()
server.shutdown()
(P/'font-review-proof.json').write_text(json.dumps(proof,indent=2))
# Contact sheet using only actual browser screenshots, no re-created/mock text.
imgs=[Image.open(P/(v[1]+'-actual-preview.png')).convert('RGB') for v in variants]
W=1280;gap=24;card=400;out=Image.new('RGB',(W,max(i.height for i in imgs)+142),'#f1f5f7');d=ImageDraw.Draw(out)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
d.text((24,18),'WARD PLANNER · NEW TYPE OPTIONS',font=f,fill='#153650')
d.text((26,59),'Actual program paper, same content and border · Design review only',font=small,fill='#52697a')
for i,(im,v) in enumerate(zip(imgs,variants)):
 x=20+i*(card+gap);d.text((x,91),v[0],font=small,fill='#153650')
 d.text((x,112),v[-1],font=small,fill='#52697a')
 out.paste(im,(x,137))
out.save(P/'Ward-Planner-New-Typefaces.png')
