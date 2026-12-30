"""Disposable emulator-only HTTPS fixture. It never connects upstream or publishes releases.
Exact production 0.2.14 validates the same official HTTPS hostnames, using a CA installed
only in this isolated emulator system trust. The signed APK bytes and verifier are unchanged."""
import ssl,socketserver,hashlib,json,re,time,os
from pathlib import Path
from urllib.parse import urlsplit,parse_qsl
ROOT=Path(os.environ['WARD_FIXTURE_ROOT']);CA=Path(os.environ['WARD_FIXTURE_CA'])
repo="sir-eloyou/ward-program-planner";origin="https://github.com/"+repo
canonical="Ward-Planner-React-Native.apk";signer="fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c";pkg="com.angelocaringal.wardplanner.nativepreview"
candidate=(ROOT/'out'/canonical).read_bytes();future=(ROOT/'qa-future-only/QA-FUTURE-DO-NOT-PUBLISH.apk').read_bytes()
raw15=(ROOT/'out/ward-planner-update.json').read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
m15=json.loads(raw15);assert m15['versionName']=="0.2.15" and m15['versionCode']==18 and m15['apk']['sha256']==sha(candidate) and m15['apk']['size']==len(candidate) and m15['signerSha256']==signer
def future_manifest(binary):
 tag="v0.2.16-rn-preview.1"
 return json.dumps({'schemaVersion':1,'repository':repo,'package':pkg,'signerSha256':signer,'versionName':'0.2.16','versionCode':19,'tag':tag,'releaseUrl':origin+'/releases/tag/'+tag,'notes':{'en':['Synthetic QA-only update. This release will never be published.']},'apk':{'fileName':canonical,'size':len(binary),'sha256':sha(binary),'url':origin+'/releases/download/'+tag+'/'+canonical}},separators=(',',':')).encode('ascii')
raw16=future_manifest(future);rawWrong=future_manifest(candidate)
def corrupt(b):
 n=len(b)//2;return b[:n]+bytes([b[n]^1])+b[n+1:]
def fixture(mode):
 if mode=="none":return None,None
 if mode=="bad15":return raw15,corrupt(candidate)
 if mode=="good15":return raw15,candidate
 if mode=="bad16":return raw16,corrupt(future)
 if mode=="wrong16":return rawWrong,candidate
 if mode in ("good16","network16"):return raw16,future
 raise ValueError("unknown mode")
def listing(raw):
 if raw is None:return b"[]"
 m=json.loads(raw);apk=m['apk'];return json.dumps([{'tag_name':m['tag'],'html_url':m['releaseUrl'],'draft':False,'prerelease':True,'assets':[{'name':canonical,'state':'uploaded','size':apk['size'],'digest':'sha256:'+apk['sha256'],'browser_download_url':apk['url']},{'name':'ward-planner-update.json','state':'uploaded','size':len(raw),'digest':'sha256:'+sha(raw),'browser_download_url':apk['url'].rsplit('/',1)[0]+'/ward-planner-update.json'}]}],separators=(',',':')).encode('ascii')
def line(f):
 b=f.readline(10000)
 if len(b)>=10000:raise ValueError("oversize request line")
 return b.decode("ascii").strip()
def drain(f):
 for _ in range(80):
  if not line(f):return
 raise ValueError("headers too large")
class Proxy(socketserver.StreamRequestHandler):
 def handle(self):
  try:
   self.connection.settimeout(35);req=line(self.rfile);drain(self.rfile)
   m=re.fullmatch(r'CONNECT (api\.github\.com|github\.com):443 HTTP/1\.[01]',req)
   if not m:self.connection.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");return
   host=m[1];self.connection.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
   ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(CA/(host+".crt"),CA/(host+".key"))
   with ctx.wrap_socket(self.connection,server_side=True) as sock:
    f=sock.makefile('rb');r=line(f);drain(f)
    req=re.fullmatch(r'GET ([^ ]+) HTTP/1\.[01]',r)
    status=200;mime="application/json";data=b""
    mode=(ROOT/'fixture-mode.txt').read_text().strip();raw,apk=fixture(mode)
    target=req[1] if req else ""
    u=urlsplit(target);assert not u.netloc or u.hostname==host
    path=u.path;query=u.query
    pairs=parse_qsl(query,keep_blank_values=True);cache=[v for k,v in pairs if k=='_'];params=[(k,v) for k,v in pairs if k!='_'];cache_ok=len(cache)<=1 and all(re.fullmatch(r'[0-9]{1,20}',v) is not None for v in cache)
    if host=="api.github.com" and path.lower()==("/repos/"+repo+"/releases").lower() and cache_ok and params==[("per_page","15")]:data=listing(raw)
    elif host=="github.com" and raw:
     manifest=json.loads(raw);base="/"+repo+"/releases/download/"+manifest['tag']+"/"
     if path==base+"ward-planner-update.json" and cache_ok and not params:data=raw
     elif path==base+canonical and cache_ok and not params:
      if mode=="network16":status=503;data=b""
      else:data=apk;mime="application/octet-stream"
     else:status=404
    else:status=404
    reason={200:"OK",404:"Not Found",503:"Service Unavailable"}[status]
    sock.sendall(f"HTTP/1.1 {status} {reason}\r\nContent-Type: {mime}\r\nContent-Length: {len(data)}\r\nConnection: close\r\nCache-Control: no-store\r\n\r\n".encode('ascii'))
    print("QA local fixture",mode,host,repr(target),repr(r),status,mime,len(data),flush=True)
    if mime=="application/octet-stream":
     for p in range(0,len(data),65536):
      sock.sendall(data[p:p+65536]);time.sleep(.009)
    else:sock.sendall(data)
  except (OSError,ValueError,ssl.SSLError):return
class Server(socketserver.ThreadingTCPServer):
 allow_reuse_address=True;daemon_threads=True
Server(("0.0.0.0",8888),Proxy).serve_forever()
