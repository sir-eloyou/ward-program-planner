"""Disposable emulator HTTPS CONNECT tunnel. TLS remains end-to-end; no interception."""
import socket,socketserver,select
HOSTS={'api.github.com','github.com','release-assets.githubusercontent.com','objects.githubusercontent.com','github-releases.githubusercontent.com'}
class Tunnel(socketserver.StreamRequestHandler):
 def handle(self):
  try:
   line=self.rfile.readline(4096).decode('ascii').strip().split()
   if len(line)!=3 or line[0]!='CONNECT' or ':' not in line[1]:return
   host,port=line[1].rsplit(':',1);host=host.lower()
   for i in range(80):
    if self.rfile.readline(8192) in (b'\r\n',b'\n',b''):break
   if host not in HOSTS or port!='443':
    self.wfile.write(b'HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n');return
   print('HTTPS tunnel public host',host,flush=True)
   with socket.create_connection((host,443),timeout=20) as upstream:
    self.wfile.write(b'HTTP/1.1 200 Connection Established\r\n\r\n');self.wfile.flush()
    sockets=[self.connection,upstream]
    self.connection.settimeout(None);upstream.settimeout(None)
    while True:
     read,_,_=select.select(sockets,[],[],60)
     if not read:return
     for a in read:
      b=a.recv(65536)
      if not b:return
      (upstream if a is self.connection else self.connection).sendall(b)
  except (OSError,ValueError,UnicodeError):return
class Server(socketserver.ThreadingTCPServer):
 allow_reuse_address=True;daemon_threads=True
with Server(('127.0.0.1',8888),Tunnel) as srv:srv.serve_forever()
