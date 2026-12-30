"""Verified build-time original OFL fonts -> deterministic static faces.
No remote font request in the app or browser. The same output TTF files are
used for native preview, native print, browser preview and browser PDF.
Modified static instances use fresh internal family names; source copyrights
and full OFL 1.1 notices are preserved in the generated license bundle.
"""
import pathlib,hashlib,json,urllib.request,concurrent.futures,os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
P=pathlib.Path(__file__).resolve().parent
sources=json.loads((P/'extra-paper-font-sources.json').read_text())
original=P/'extra-paper-font-originals';original.mkdir(exist_ok=True)
def digest(x):
 return hashlib.sha1(('blob '+str(len(x))+'\0').encode()+x).hexdigest()
def get(source):
 f=original/source['name']
 if f.exists():
  b=f.read_bytes()
 else:
  b=urllib.request.urlopen(source['url'],timeout=90).read()
 assert len(b)==source['size'] and digest(b)==source['sha'],source['name']
 if not f.exists():f.write_bytes(b)
 return source['name'],b
with concurrent.futures.ThreadPoolExecutor(6) as ex:raw=dict(ex.map(get,sources))
# Same faces/weights as the approved actual browser/PDF design. Avoid using
# reserved names in modified fonts; UI names are style labels/attribution only.
families=[
 ('cormorantgaramond','WardElegant',[(500,'Medium'),(600,'Semibold')]),
 ('librebaskerville','WardReadable',[(400,'Regular'),(700,'Bold')]),
 ('montserrat','WardGeometric',[(400,'Regular'),(500,'Medium'),(700,'Bold')])
]
sample='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz 0123456789 ñÑ áÁ éÉ íÍ óÓ úÚ üÜ àÀ èÈ îÎ ûÛ çÇ ’“”—· José María Peña Panalangin Pag-ampo Mga awit mga pangadyî Pagtipon'
manifest={};licenses={}
for slug,family,weights in families:
 license=raw[slug+'.OFL.txt'].decode('utf-8');assert 'SIL OPEN FONT LICENSE' in license.upper() and 'VERSION 1.1' in license.upper();licenses[slug]=license
 for weight,suffix in weights:
  alias=family+suffix;out=P/('extra-'+alias.lower()+'.ttf')
  with TTFont(original/(slug+'.ttf'),recalcTimestamp=False) as variable:
   font=instantiateVariableFont(variable,{'wght':weight},inplace=False)
   font.recalcTimestamp=False
   assert 'fvar' not in font and font['OS/2'].usWeightClass==weight
   # Keep the original family source attribution in license, copyright and
   # trademark metadata, but replace internal modified family/style names.
   rename={1:family,2:suffix,3:family+'-'+suffix+'-WardPlanner',4:family+' '+suffix,6:family+'-'+suffix,16:family,17:suffix,18:family+' '+suffix,21:family,22:suffix,25:family}
   names=font['name']
   for record in list(names.names):
    if record.nameID in rename:names.setName(rename[record.nameID],record.nameID,record.platformID,record.platEncID,record.langID)
   for i,v in rename.items():
    names.setName(v,i,3,1,0x409)
   cmap=font.getBestCmap();missing=sorted(set(c for c in sample if ord(c) not in cmap));assert not missing,(alias,missing)
   font.save(out)
  with TTFont(out) as verify:
   assert 'fvar' not in verify and verify['OS/2'].usWeightClass==weight
   assert all((not x.toUnicode().startswith('Libre Baskerville')) for x in verify['name'].names if x.nameID in rename)
  b=out.read_bytes();manifest[alias]={'file':out.name,'family':family,'weight':weight,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'glyphs':len(cmap),'license':slug}
  print(alias,weight,len(b),'bytes, sample glyphs verified')
(P/'extra-paper-font-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(P/'extra-paper-font-licenses.json').write_text(json.dumps(licenses,ensure_ascii=True,indent=2)+'\n')
print('PASS exact original OFL source hashes, seven deterministic static weights, fresh internal names, Latin/Latin-ext coverage; total',sum(x['bytes'] for x in manifest.values()),'bytes')
