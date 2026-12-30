from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,json
F=Path('/tmp/ward-native-parity-print');O=Path('native-parity-pdf');O.mkdir(exist_ok=True)
proof=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--no-sandbox'])
 for head,name in [(4,'compact-program'),(5,'program-first')]:
  for half in [False,True]:
   src=F/(('half-' if half else '')+f'header-{head}-type-0.html')
   p=browser.new_page(viewport={'width':1000,'height':1200});p.route('**/*',lambda r:r.abort())
   p.set_content(src.read_text(),wait_until='domcontentloaded');p.evaluate('document.fonts.ready');p.emulate_media(media='print')
   parent=p.locator('.paper-head-split' if head==4 else '.paper-head-first').first
   assert parent.evaluate('(el)=>getComputedStyle(el).display')==('block' if half else 'flex')
   path=O/(name+('-half' if half else '-full')+'.pdf');p.pdf(path=str(path),prefer_css_page_size=True,print_background=True)
   txt=subprocess.run(['pdftotext',str(path),'-'],check=True,capture_output=True,text=True).stdout
   norm=' '.join(txt.split()).casefold()
   assert all(v.casefold() in norm for v in ['The Church of','Jesus Christ','of Latter-day Saints','Sample Ward','Example Stake','Sacrament Meeting','Attendance: 17']),norm[:500]
   subprocess.run(['pdftoppm','-f','1','-singlefile','-scale-to','1200','-png',str(path),str(path.with_suffix(''))],check=True,capture_output=True)
   proof.append({'layout':name,'half':half,'title':'Sacrament Meeting','ward':'Sample Ward','stake':'Example Stake','attendance':17,'frame':7,'symbol':1,'typography':0,'renderedExactNativePrintHtml':True});p.close()
 browser.close()
(O/'matching-print-proof.json').write_text(json.dumps(proof,indent=2))
print('PASS four actual native print HTML PDFs with same synthetic device data and format')
