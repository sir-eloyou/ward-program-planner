"""Compact header design review. All records and share links synthetic, localhost only."""
import base64,gzip,json,math,pathlib,re,subprocess,threading,xml.etree.ElementTree as ET
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
R=pathlib.Path(__file__).resolve().parent;OUT=R/'proof';OUT.mkdir(exist_ok=True);state={'base':True}
OLD=json.loads((R/'base/candidate/ward-release.json').read_text())['revision'];NEW=json.loads((R/'candidate/ward-release.json').read_text())['revision']
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(R/('base/candidate' if state['base'] else 'candidate')),**kw)
 def log_message(self,*a):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
 def do_GET(self):
  if self.path=='/api/apk-download-count':
   b=json.dumps({'status':'ok','scope':'public-primary-apk-downloads','totalDownloads':350,'checkedAt':'2026-12-30T01:20:00Z','counts':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',8892),H);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:8892'
def shared(doc):return origin+'/#program-v1='+base64.urlsafe_b64encode(gzip.compress(json.dumps(doc,ensure_ascii=False).encode())).decode().rstrip('=')
title='Sacrament Meeting';church='The Church of Jesus Christ of Latter-day Saints'
short={'l':0,'title':title,'meta':'Sample Ward · Example Stake · 3 January 2027 · 09:00','script':False,'paperInfo':{'ward':'Sample Ward','stake':'Example Stake','details':'Sunday, 3 January 2027 · 09:00'},'paperStyle':{'frame':7,'mark':1,'header':1,'columns':1,'typography':0},'rows':[['Presiding','Bishop Sample'],['Opening hymn','#2 · The Spirit of God'],['Opening prayer','Sister Sample'],['Closing prayer','Brother Sample']]}
legacy={**short,'paperStyle':{'frame':2,'mark':1},'title':'Legacy original program'}
def context(browser,w,h):
 c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,service_workers='block',reduced_motion='reduce')
 c.route(re.compile(r'^https?://(?!127\.0\.0\.1:8892(?:/|$))'),lambda r:r.abort())
 return c
def open_shared(p,doc):
 p.goto('about:blank');p.goto(shared(doc));a=p.locator('article.sharedPaper');expect(a).to_be_visible(timeout=30000)
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
 expect(p.locator('meta[name=ward-release]')).to_have_attribute('content',OLD if state['base'] else NEW)
 p.evaluate('document.fonts.ready');return a
def geometry(p,a,header,ty):
 h=a.locator('.paper-heading');expect(h).to_have_count(1);expect(h).to_have_class(re.compile('paper-heading-'+str(header)));expect(h).to_have_class(re.compile('paper-type-'+str(ty)))
 expect(h.locator('.paper-church-name')).to_have_attribute('aria-label',church);expect(h.locator('.paper-church-line')).to_have_count(3)
 if ty==1:expect(h.locator('.paper-church-line.line-2')).to_have_css('font-weight','700')
 else:assert 'Lora' in h.locator('.paper-church-line.line-2').evaluate('(e)=>getComputedStyle(e).fontFamily')
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
 assert a.evaluate('(e)=>e.scrollWidth<=e.clientWidth+2')
 data=h.evaluate("""e=>{let r=e.getBoundingClientRect(),items=[...e.querySelectorAll('.paper-church-line,.paper-ward-name,.paper-stake-name,.paper-actual-title,.paper-date-meta,.churchSymbol')].filter(x=>x.getBoundingClientRect().width>0&&x.getBoundingClientRect().height>0);return {height:r.height,width:r.width,inside:items.every(x=>{let b=x.getBoundingClientRect();return b.left>=r.left-2&&b.right<=r.right+2&&b.top>=r.top-2&&b.bottom<=r.bottom+2&&x.scrollWidth<=x.clientWidth+2}),rects:items.map(x=>{let b=x.getBoundingClientRect();return {name:x.className,x:b.x,y:b.y,r:b.right,b:b.bottom}})}}""")
 assert data['inside'],data
 for i,x in enumerate(data['rects']):
  for y in data['rects'][i+1:]:
   assert min(x['r'],y['r'])-max(x['x'],y['x'])<=2 or min(x['b'],y['b'])-max(x['y'],y['y'])<=2,(header,ty,x,y)
 return {'height':data['height'],'bodyfont':a.locator('.ward-paper-body').evaluate('(e)=>getComputedStyle(e).fontSize'),'rows':a.locator('.ward-paper-item').all_text_contents()}
def bbox_pdf(file,required,header=None):
 txt=subprocess.run(['pdftotext',str(file),'-'],check=True,capture_output=True,text=True).stdout
 norm=' '.join(txt.split()).casefold();assert all(x.casefold() in norm for x in required),norm[:400]
 for i in range(1,61):assert txt.count(f'ITEM{i:02d}')==1,(i,txt.count(f'ITEM{i:02d}'))
 xml=subprocess.run(['pdftotext','-bbox-layout',str(file),'-'],check=True,capture_output=True,text=True).stdout
 root=ET.fromstring(xml);ns={'x':'http://www.w3.org/1999/xhtml'};pages=root.findall('.//x:page',ns);assert pages
 for page_i,page in enumerate(pages):
  if page_i==0 and header in (1,2,3,4):
   words=page.findall('.//x:word',ns)
   saints=next((x for x in words if (x.text or '').casefold()=='saints'),None);ward=next((x for x in words if (x.text or '').casefold()=='sample'),None)
   assert saints is not None and ward is not None and float(ward.attrib['yMin'])>=float(saints.attrib['yMax'])+.5,('Church-to-ward PDF baseline clearance',file,saints.attrib if saints is not None else None,ward.attrib if ward is not None else None)
  pw=float(page.attrib['width']);ph=float(page.attrib['height']);lines=page.findall('.//x:line',ns)
  boxes=[]
  for l in lines:
   words=l.findall('x:word',ns)
   if not words:continue
   for x in words:
    q=[float(x.attrib[k]) for k in ('xMin','yMin','xMax','yMax')]
    assert q[0]>=18 and q[1]>=14 and q[2]<=pw-18 and q[3]<=ph-14,(file,q,pw,ph,x.text)
   boxes.append((float(l.attrib['xMin']),float(l.attrib['yMin']),float(l.attrib['xMax']),float(l.attrib['yMax']), ' '.join(x.text or '' for x in words)))
  for i,a in enumerate(boxes):
   for b in boxes[i+1:]:
    if min(a[2],b[2])-max(a[0],b[0])>3 and min(a[3],b[3])-max(a[1],b[1])>1.5:
     raise AssertionError(('PDF text overlap',file,a,b))
 return len(pages)
def nav(p,name):
 b=p.locator('.desktop-ward-nav').get_by_role('button',name=name,exact=True)
 if b.count() and b.first.is_visible():b.first.click()
 else:p.locator('.ward-mobile-nav-toggle').click();p.locator('.ward-mobile-nav-panel').get_by_role('menuitem',name=name,exact=True).click()
def long_pdf(browser):
 state['base']=False;c=context(browser,390,844);p=c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
 long={**short,'paperStyle':{**short['paperStyle'],'header':5,'typography':2,'columns':2},'rows':[[f'Section {i:02d}',f'ITEM{i:02d} · Synthetic name and meeting detail.'] for i in range(1,61)]}
 a=open_shared(p,long);expect(a.locator('.ward-paper-item')).to_have_count(60)
 p.emulate_media(media='print');f=OUT/'compact-long-print.pdf';p.pdf(path=str(f),format='A4',print_background=True,prefer_css_page_size=True);p.emulate_media(media='screen')
 print('Long printed PDF pages',bbox_pdf(f,['The Church of','Jesus Christ','of Latter-day Saints','Sample Ward',title]),flush=True)
 # A real local editor and 60 public speakers in its own isolated IndexedDB fixture.
 p.goto('about:blank');p.goto(origin);expect(p.locator('#root .hero')).to_be_visible()
 if p.locator('.planner-advisory').count():p.locator('.planner-advisory').get_by_role('button',name='Got it',exact=True).click()
 p.get_by_role('button',name='Sacrament Meeting',exact=True).first.click();p.get_by_label('Title',exact=True).fill('Synthetic 60-section handout');p.get_by_role('button',name='Back',exact=True).click()
 p.evaluate("""async()=>{let db=await new Promise((ok,bad)=>{let r=indexedDB.open('ward-planner');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});await new Promise((ok,bad)=>{let tx=db.transaction('state','readwrite'),s=tx.objectStore('state'),r=s.get(1);r.onsuccess=()=>{let v=r.result,i=v.list.find(x=>x.title==='Synthetic 60-section handout');if(!i){bad(Error('fixture missing'));return}i.ward='Sample Ward';i.stake='Example Stake';i.paperStyle={frame:7,mark:1,header:5,columns:2,typography:2};let speaker=i.items.find(x=>x.k===7);if(!speaker){bad(Error('speaker fixture missing'));return}i.items=Array.from({length:60},(_,n)=>({...structuredClone(speaker),id:'synthetic-row-'+(n+1),name:'ITEM'+String(n+1).padStart(2,'0')+' synthetic person',hidden:false,public:true,notes:'PRIVATE_NOTE_EXCLUDE'}));s.put(v)};tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}""")
 p.reload(wait_until='domcontentloaded');expect(p.locator('#root .hero')).to_be_visible();nav(p,'Programs');p.locator('.wp-entry').filter(has_text='Synthetic 60-section handout').locator('.wp-title').click()
 p.locator('.ward-mobile-editor-tabs').get_by_role('button',name='Preview',exact=True).click();a=p.locator('.preview-layout article[data-ward-handout]');expect(a.locator('.ward-paper-item')).to_have_count(60)
 p.locator('.preview-layout .preview-share').click();button=p.locator('dialog.share').get_by_role('button',name='PDF',exact=True);expect(button).to_be_enabled(timeout=30000)
 with p.expect_download() as dl:button.click()
 f=OUT/'compact-long-share.pdf';dl.value.save_as(str(f))
 print('Long downloaded Share PDF pages',bbox_pdf(f,['The Church of','Jesus Christ','of Latter-day Saints','Sample Ward','Synthetic 60-section handout']),flush=True)
 assert 'PRIVATE_NOTE_EXCLUDE' not in subprocess.run(['pdftotext',str(f),'-'],capture_output=True,text=True,check=True).stdout
 p.locator('dialog.share').get_by_role('button',name='Close',exact=True).click()
 # Exercise the actual Download PDF implementation with every approved layout/type and a 60-item list.
 for header,name in enumerate(['Reverent Classic','Modern Ward','Quiet Editorial','Compact Program','Program First'],1):
  for ty,label in enumerate(['Classic Serif','Modern Sans','Editorial']):
   p.locator('.preview-layout .preview-design').click();picker=p.locator('.preview-layout .ward-compact-picker');expect(picker).to_be_visible()
   picker.get_by_role('tab',name='Header').click();picker.get_by_role('button',name=name,exact=False).click()
   picker.get_by_role('tab',name='Type').click();picker.get_by_role('button',name=label,exact=False).click()
   p.locator('.preview-layout .preview-design').click()
   p.locator('.preview-layout .preview-share').click();d=p.locator('dialog.share');button=d.get_by_role('button',name='PDF',exact=True);expect(button).to_be_enabled(timeout=30000)
   with p.expect_download() as dl:button.click()
   path=OUT/f'compact-share-header{header}-type{ty}.pdf';dl.value.save_as(str(path))
   count=bbox_pdf(path,['The Church of','Jesus Christ','of Latter-day Saints','Sample Ward','Synthetic 60-section handout'],header=header)
   d.get_by_role('button',name='Close',exact=True).click()
   print('PASS Download PDF 60 sections',name,label,count,'pages',flush=True)
 assert not errs,errs;c.close()
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox']);stats=[]
 for w,h in [(320,760),(390,844),(768,1024),(1366,900)]:
  baseline={}
  for before in [True,False]:
   state['base']=before;c=context(browser,w,h);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   for head in range(1,6):
    for ty in range(3):
     doc={**short,'paperStyle':{**short['paperStyle'],'header':head,'typography':ty}}
     a=open_shared(p,doc);m=geometry(p,a,head,ty);key=(head,ty)
     if before:baseline[key]=m
     else:
      oldm=baseline[key]; pct=(1-m['height']/oldm['height'])*100;assert 8<=pct<=45,(w,head,ty,pct,oldm,m)
      assert m['bodyfont']==oldm['bodyfont'] and m['rows']==oldm['rows'],(w,head,ty)
      stats.append({'width':w,'header':head,'type':ty,'before':round(oldm['height'],2),'after':round(m['height'],2),'reduction':round(pct,2)})
     if ty==0 and ((head==1 and w in [390,768]) or (not before and w==768 and head in [2,3,4,5])):
      a.screenshot(path=str(OUT/f"{'before' if before else 'after'}-{w}-header{head}.png"))
   a=open_shared(p,legacy);expect(a.locator('.paper-heading')).to_have_count(0)
   if before:legacyheight=a.bounding_box()['height']
   else:
    assert abs(a.bounding_box()['height']-legacyheight)<1,('Legacy Original changed',w)
    p.evaluate("window.wardAppearance.set('dark')");expect(p.locator('html')).to_have_attribute('data-ward-theme','dark')
    for head in range(1,6):
     a=open_shared(p,{**short,'paperStyle':{**short['paperStyle'],'header':head,'typography':1}});geometry(p,a,head,1)
     expect(a.locator('.paper-heading')).to_have_css('background-color','rgb(255, 254, 250)')
     if head==1 and w==390:a.screenshot(path=str(OUT/'after-dark-phone.png'))
   assert not errors,errors;c.close()
  print('PASS',w,h,'15 heading/typography combinations, legacy original unchanged, dark mode',flush=True)
 long_pdf(browser)
 (OUT/'measurements.json').write_text(json.dumps(stats,indent=2));browser.close()
server.shutdown()
