#!/usr/bin/env python3
"""
HTTP vs HTTPS login demo server (for your own Wireshark lab only).

  HTTP  -> http://<ip>:8080/
  HTTPS -> https://<ip>:8443/   (self-signed cert, browser will warn: that's fine)

Usage:  python3 login_lab.py
Needs:  openssl installed (used once to make a self-signed cert).
Use FAKE credentials only (e.g. user: student / pass: Test@1234).
"""
import http.server, ssl, subprocess, threading, os, urllib.parse

PAGE = b"""<!DOCTYPE html>
<html><head><title>Lab Login</title></head>
<body style="font-family:sans-serif;max-width:320px;margin:60px auto">
<h2>Demo Login</h2>
<form method="POST" action="/login">
  <input name="username" placeholder="Username"><br><br>
  <input name="password" type="password" placeholder="Password"><br><br>
  <button type="submit">Log in</button>
</form></body></html>"""

class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, body, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(PAGE)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = urllib.parse.parse_qs(self.rfile.read(n).decode())
        print("Server received:", {k: v[0] for k, v in data.items()})
        self._send(b"<h3>Login received (demo only).</h3>")

def make_cert():
    if not (os.path.exists("cert.pem") and os.path.exists("key.pem")):
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-keyout", "key.pem", "-out", "cert.pem", "-days", "7",
                        "-subj", "/CN=lab.local"], check=True,
                       stderr=subprocess.DEVNULL)

def serve(port, tls):
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler)
    if tls:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain("cert.pem", "key.pem")
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.serve_forever()

if __name__ == "__main__":
    make_cert()
    threading.Thread(target=serve, args=(8443, True), daemon=True).start()
    print("HTTP on :8080   HTTPS on :8443   (Ctrl+C to stop)")
    serve(8080, False)
