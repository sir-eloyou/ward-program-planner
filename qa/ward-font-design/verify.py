import pathlib,json,hashlib,urllib.request,concurrent.futures
from fontTools.ttLib import TTFont
P=pathlib.Path('font-design');P.mkdir(exist_ok=True)
sources=json.loads(pathlib.Path('qa/ward-font-design/sources.json').read_text())
def fetch(x):
 b=urllib.request.urlopen(x['url'],timeout=90).read()
 assert len(b)==x['size'] and hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==x['sha']
 (P/x['name']).write_bytes(b)
 return {**x,'sha256':hashlib.sha256(b).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(6) as ex:result=list(ex.map(fetch,sources))
text='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz 0123456789 ñÑ áÁ éÉ íÍ óÓ úÚ üÜ àÀ èÈ îÎ ûÛ çÇ ’“”—· José María Peña Panalangin Pag-ampo Mga awit mga pangadyî Pagtipon'
coverage=[]
for f in P.glob('*.ttf'):
 q=TTFont(f);cm=q.getBestCmap();missing=sorted(set(c for c in text if ord(c) not in cm));assert not missing
 lic=(P/(f.stem+'.OFL.txt')).read_text().upper();assert 'SIL OPEN FONT LICENSE' in lic and 'VERSION 1.1' in lic
 coverage.append({'font':f.name,'size':f.stat().st_size,'glyphs':len(cm),'missing':missing,'license':'SIL OFL 1.1','variableAxes':[(x.axisTag,x.minValue,x.maxValue) for x in q['fvar'].axes]})
(P/'font-license-and-coverage.json').write_text(json.dumps({'sources':result,'coverage':coverage,'totalUnmodifiedFontBytes':sum(x['size'] for x in coverage)},indent=2))
print('PASS verified original OFL font bytes and Latin/Latin-ext sample coverage',coverage)
