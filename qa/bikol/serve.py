"""Local PWA test server with HTTP cache semantics suitable for a same-origin
version switch. SimpleHTTPRequestHandler's whole-second Last-Modified cannot
distinguish fixtures generated in the same second; HTML and SW must revalidate
against the changed bytes. This local-only server uses no network services."""
import sys,http.server
from pathlib import Path
class Handler(http.server.SimpleHTTPRequestHandler):
 def do_GET(self):
  route=self.path.split("?",1)[0]
  if route in ("/","/index.html","/sw.js"):
   for key in ("If-Modified-Since","If-None-Match"):
    if self.headers[key] is not None:del self.headers[key]
  return super().do_GET()
 def end_headers(self):
  if self.path.split("?",1)[0] in ("/","/index.html","/sw.js"):
   self.send_header("Cache-Control","no-cache, max-age=0, must-revalidate")
  super().end_headers()
root=sys.argv[1]
http.server.ThreadingHTTPServer(("127.0.0.1",8769),lambda *a,**kw:Handler(*a,directory=root,**kw)).serve_forever()
