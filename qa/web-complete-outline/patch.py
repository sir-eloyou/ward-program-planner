"""Recover exactly the pinned authorized public Ward Planner shell and create a CSS/asset-only review."""
from pathlib import Path
import urllib.request,hashlib,json,re,shutil
ROOT=Path('ward-complete-web-review');BASE=ROOT/'before';AFTER=ROOT/'after';PATCH=ROOT/'patch'
HOSTS=['https://ward-program-planner.vercel.app']
PINS={
  "/assets/apk-download-counter-f2bc141dceed.js": "05e3cc452478d2f1d86c0498f9bcef8563002ad9",
  "/DejaVu-LICENSE.txt": "ced4273fc44f83c1820df98cd628781c50b45264",
  "/assets/apk-download-counter-0712c9b79477.js": "bb383055f4d6bcae9d1ad255a8f6ad4dd4ffd929",
  "/assets/apk-download-counter-5f50bc4c3a2a.js": "b12cdcccab5e82093f275cffcb9ff2ebadc70406",
  "/assets/apk-download-counter-6fea471736be.js": "f6a7ff24ec8a62c39e3ee4365295de984d28548c",
  "/assets/apk-download-counter-72851935f253.js": "58c7e21c83174f08d48ff5d4d7af5c9ada3a2990",
  "/assets/apk-download-counter-8d66f1e03a21.js": "f40f4c2081af69d76ffcd2459c8fae170c9db5a8",
  "/assets/apk-download-counter-e056e1dfc447.js": "93f7a1b87b3668acffc8c2ba5a63f9baf0536130",
  "/assets/apk-download-counter-e5f421f6d4b6.js": "53c718d568eecd4c111449a082ba84612ec8a5d1",
  "/assets/html2canvas-Bmkslshv.js": "d595d937b6aa5fe1e7033363b3365a4855a4df79",
  "/assets/html2canvas-bikol-323e30082744.js": "5e94041157dd58a29a2e7bd1e5e11924062cd46f",
  "/assets/html2canvas-bikol-nav-2f6b5ad5eab7.js": "99055f20f4f64ff48ba1d79b3729a80b62888de9",
  "/assets/html2canvas-bikol-planner-37e75b7d3007.js": "913b536b070408440284d76c5fc24242bb14fb14",
  "/assets/html2canvas-bikol-preview-79c24debb5fc.js": "0058cf048c625b390df0fbab90d5eed5dcbef092",
  "/assets/html2canvas-bikol-refined-41bc7ba8b3f0.js": "0a9c7f66d8918b6124747de406e19a6d8bccb67f",
  "/assets/html2canvas-conduct-5bd64115a652.js": "913065fc7b123f81baa38ba652fc367a34ae1d4e",
  "/assets/index-3JL4o8XR.js": "b7f018134511cebddee476e5b8de1efc41222898",
  "/assets/index-DF-UVCUi.css": "c98e95ac2d3df6e01cddaa8829957acc1563a99c",
  "/assets/index-bikol-nav-2f6b5ad5eab7.js": "9f44e35ff20fad4d4bff6eb95cad0afc39e66873",
  "/assets/index-bikol-planner-37e75b7d3007.js": "791a11ce225a2b994f3da5bdd13e4fd5cd4de939",
  "/assets/index-bikol-preview-79c24debb5fc.js": "4a7b0810b51faecdb12660d1ebd17f4b487c6ded",
  "/assets/index-bikol-refined-41bc7ba8b3f0.js": "5c9c6cab0d3d5e4361749308f3d023d9309785f0",
  "/assets/index-bikol-review-323e30082744.js": "6cf16ec1ad3d61b3f53e43a8390ccd01ac5da418",
  "/assets/index-conduct-review-5bd64115a652.js": "60f09a37eda7c1062b128cdb2bbe37078369472c",
  "/assets/index-es-bikol-323e30082744.js": "31986ac8018d615d146d42bd957ad40e9c58546f",
  "/assets/index-es-bikol-nav-2f6b5ad5eab7.js": "c4a8497cce0b79eb56536626ed8d361b195134c7",
  "/assets/index-es-bikol-planner-37e75b7d3007.js": "25648d4b9cbfeba2f040b859a1f4bc1da9056744",
  "/assets/index-es-bikol-preview-79c24debb5fc.js": "979cbe7bcd6d0cf72bbac2dfa1353b934576abad",
  "/assets/index-es-bikol-refined-41bc7ba8b3f0.js": "aef6a1088d59d10f1fa5f6626786152448bf9d11",
  "/assets/index-es-conduct-5bd64115a652.js": "645af12b1dc9198beae778329cdd06fc31df5e46",
  "/assets/index-hymn-edition-43b2ffdf4036.js": "275ac2fb6c0812a5826b4760c985a0f3b0b30f4c",
  "/assets/index-rn-download-3ffe56383d5e.js": "ca5373b025df796dfe4749da5478bd01b643b545",
  "/assets/index-rn-download-73ce97693e99.js": "5aa47ca4fec99260bfadc92d6485d758b56f88b8",
  "/assets/index.es-7wQpOgKt.js": "ec3683fe218a2cf77a6ab4111d499e42d248521f",
  "/assets/jspdf-bikol-323e30082744.js": "dfe71f7028e637be371dd17bcb2601cfdb9ede5d",
  "/assets/jspdf-bikol-nav-2f6b5ad5eab7.js": "c5fadc6d2ceb94a9083b5a51cb269af9a736975b",
  "/assets/jspdf-bikol-planner-37e75b7d3007.js": "6bede0a03cd0c58f129eb44b3a50d6f7076cd90f",
  "/assets/jspdf-bikol-preview-79c24debb5fc.js": "1e120bb76188c16ecb40c26a36bf8bb7de991400",
  "/assets/jspdf-bikol-refined-41bc7ba8b3f0.js": "bb19e9ee48c7a53a340e2709b4d18734abd40e8d",
  "/assets/jspdf-conduct-5bd64115a652.js": "28588ce2ea761319770f939951f279f82cd0dc95",
  "/assets/jspdf.es.min-DUIInkA2.js": "482a458af3b01a817f44c3137de53fce3bc8aa9d",
  "/assets/lora-latin-500-normal-D8k_ACtk.woff2": "6e745c2ce21f751026fc3c383e39e8348db5bdc1",
  "/assets/purify-bikol-323e30082744.js": "6703b19e4aae240d3fb2d63dfa8f17f7fa2f034d",
  "/assets/purify-bikol-nav-2f6b5ad5eab7.js": "aaf3a9fe71ee0359ed1568704c66d5fac04a9c8f",
  "/assets/purify-bikol-planner-37e75b7d3007.js": "0905ab4f02a2c8b7ea8c90706263f38e8c319435",
  "/assets/purify-bikol-preview-79c24debb5fc.js": "0158e57ebd29b54db8fdc0af26420d5a72728cab",
  "/assets/purify-bikol-refined-41bc7ba8b3f0.js": "511fabf7e8dd18a5b8b5aaf79bc684db017cac54",
  "/assets/purify-conduct-5bd64115a652.js": "31b1cee2f4a8ad1a85a5b936a3926acd3c993733",
  "/assets/purify.es-Ce9rJHYe.js": "12372c3607285a679e591bcdb97cf46cec8095f1",
  "/assets/source-sans-3-cyrillic-ext-wght-normal-BWLgk-cw.woff2": "0dc344db9c59f9b2c5d3eab5a06c63f5d13e2ee0",
  "/assets/source-sans-3-cyrillic-wght-normal-Cr_7vCFI.woff2": "3da15cc5a2eb1e2e018de734e7d824a13b1cf049",
  "/assets/source-sans-3-extra-wght-normal-lHLfbHo8.woff2": "5d891f4c1370bf5b1b3c3132166ab49ea2ce48f3",
  "/assets/source-sans-3-greek-ext-wght-normal-BXJo2EhN.woff2": "10bb8aea245205c1a96f067987d212575936c7bc",
  "/assets/source-sans-3-greek-wght-normal-CGQoGO9x.woff2": "7488ddae40e3687bef3503adb2c4c63fbcd27151",
  "/assets/source-sans-3-latin-ext-wght-normal-hf_2iiC1.woff2": "984853e77cba92d50f66e00610422df96da45b04",
  "/assets/source-sans-3-latin-wght-normal-B9mb3m04.woff2": "8e92a354695fa63cb962129ce2d31ae1d0cc0305",
  "/assets/source-sans-3-vietnamese-wght-normal-B1oqcOhs.woff2": "c47bdeec589457773ffb0a650aac39a0e56cbc6b",
  "/assets/ward-update-ee2b54a698e2.js": "54d90b315c1692c37bdff2522668a020bf582912",
  "/church-symbol.png": "ee650074d7b24762218fee462a26c332fe82f576",
  "/icon.svg": "0ec3c07f255bffb98f913d2b29dd331a9b62c87b",
  "/index.html": "72f57f7127fb4cce7a8740ddd06eee986cef601a",
  "/manifest.webmanifest": "01e838cc15582bf7c73b86725dd607f6b5a2cb64",
  "/meeting.ttf": "50eb3570162a68de08b54f565979f243a7e5f9bb",
  "/sw.js": "f2f93cb2462be347d8d163828e20b55dbbf78c47",
  "/valley.webp": "15c37e37b290c9a61c18e1eade055b5e04832f26",
  "/ward-release.json": "9a176857049f58860b22dcbb5453b5c11aa47baf"
}
OLD='ward-refresh-20261228-2';NEW='ward-complete-outline-review-20261228'
ASSET='/assets/valley-complete-91c09e6b2ea1.webp';CSS=Path('qa/web-complete-outline/hero.css').read_text()
def digest(data):return hashlib.sha1(data).hexdigest()
def get(p):
 expected=PINS[p];errors=[]
 for host in HOSTS:
  try:
   req=urllib.request.Request(host+p,headers={'User-Agent':'Ward Planner scoped review QA'})
   with urllib.request.urlopen(req,timeout=25) as r: data=r.read()
   if digest(data)!=expected:raise ValueError('SHA1 does not match pinned deployment')
   return data
  except Exception as e:errors.append(str(e))
 raise RuntimeError(f'Pinned source {p} unavailable: {errors}')
# Fetch only the exact immutable graph used by the active service worker; older
# immutable production assets and both APIs are never changed in this review.
sw=get('/sw.js').decode();paths=json.loads(re.search(r'^const assets=(\[.*\])$',sw,re.M).group(1))
paths=list(dict.fromkeys([p for p in paths if p!='/']+['/ward-release.json']))
assert '/index.html' in paths and '/valley.webp' in paths and '/assets/index-bikol-nav-2f6b5ad5eab7.js' in paths
for p in paths:
 d=BASE/p.lstrip('/');d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(get(p))
(BASE/'sw.js').write_text(sw);shutil.copytree(BASE,AFTER,dirs_exist_ok=True)
html=(BASE/'index.html').read_text()
assert html.count('name="ward-release" content="'+OLD+'"')==1
assert 'ward-complete-outline-review-css' not in html
html=html.replace('name="ward-release" content="'+OLD+'"','name="ward-release" content="'+NEW+'"',1)
style='<style id="ward-complete-outline-review-css">\n'+CSS+'\n</style>\n'
if '</head>' in html: html=html.replace('</head>',style+'</head>',1)
elif '<body' in html: html=html.replace('<body',style+'<body',1)
else:
 # The exact deployed Vite shell omits optional head/body end tags. Insert
 # immediately before the single React root, after the existing style blocks.
 roots=list(re.finditer(r'<div\s+id=(?:"root"|\'root\'|root)(?:\s|>)',html))
 assert len(roots)==1, 'Expected one React root in implicit-body shell'
 cut=roots[0].start();html=html[:cut]+style+html[cut:]
new_sw=sw.replace('const version="'+OLD+'"','const version="'+NEW+'"',1)
new_sw=re.sub(r'^const assets=\[.*\]$',lambda m:'const assets='+json.dumps(json.loads(m.group(0).split('=',1)[1])+[ASSET]),new_sw,count=1,flags=re.M)
assert NEW in new_sw and ASSET in new_sw
derived=Path('qa/web-complete-outline/valley-ridge.webp').read_bytes()
assert hashlib.sha256(derived).hexdigest()=='91c09e6b2ea1988732261e191cab2bc96290736d77b023078231248eb1582535'
old_release=json.loads((BASE/'ward-release.json').read_text());assert old_release['revision']==OLD
changes={'index.html':html.encode(),'sw.js':new_sw.encode(),'ward-release.json':(json.dumps({**old_release,'revision':NEW},separators=(',',':'))+'\n').encode(),ASSET.lstrip('/'):derived}
for name,data in changes.items():
 for folder in [AFTER,PATCH]:
  p=folder/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
manifest={name:{'sha1':digest(data),'sha256':hashlib.sha256(data).hexdigest(),'size':len(data)} for name,data in changes.items()}
(ROOT/'manifest.json').write_text(json.dumps({'baseDeployment':'dpl_AKDPUrYeFLcr5xa7QpXzApzotwT9','originalPins':PINS,'changes':manifest},indent=2))
for p in paths:
 if p.lstrip('/') not in changes:assert (BASE/p.lstrip('/')).read_bytes()==(AFTER/p.lstrip('/')).read_bytes()
print('Exact pinned web shell; only four reviewed public files changed',manifest,flush=True)
