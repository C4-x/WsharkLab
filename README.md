# Task Assigned
To Capture a login on a plain HTTP test page and on an HTTPS page. Show what is readable in each capture and explain why HTTPS is safer.

# Learning

## How HTTP and HTTPS differ
- HTTP is the basic way of client communicating with the server, the data is transferred in plain text.
- Uses port 80 by default.
- Browser shows not secure.
Whereas,
- HTTPS is HTTP but encrypted so no one on the network except the client and the server can look inside the request.
- uses port 443 by default.
- Browser shows a padlock icon next to the URL.

## Wireshark
- Wireshark is a powerful packet analysis tool, capable of capturing traffic over any available network interface, that too in great detail.
- I got a hands on experience of Wireshark Display filters, following packet streams, searching for packets, saving capture for later analysis.

# Lab Setup

*Tried a single machine setup, running the server on a VM with bridged adapter, couldn't find the POST requests in the network capture. Had to use a 2 machine setup.*

1. Machine intercepting the traffic using Wireshark.
2. Machine hosting the HTTP and HTTPS server.

![alt text](Screenshots/1.jpg)
			*(Machine 1 on the left, Machine 2 on the right)*

## Machine 1 (172.22.96.98)

**Running Wireshark 4.6.10, Capturing traffic on Wi-Fi**

![alt text](Screenshots/2.png)

## Machine 2 (172.22.96.2)

![alt text](Screenshots/3.png)
			*Screenshot captured after submitting the forms*


*Running the following python script.*

```python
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

```

## Capturing The Traffic
Start a Wireshark capture on **Wi-Fi** 

![alt text](Screenshots/4.png)

Once Wireshark is started and **capturing traffic** on Wi-Fi head to the login pages.

![alt text](Screenshots/5.png)

After submitting forms on both HTTP and HTTPS pages, **Stop the capture** and start analyzing the captured traffic

### HTTP (Port 8080)

1. Applying the Filter **http** we get the following
![alt text](Screenshots/6.png)

2. Right clicking the packets whose No. is **660** and following the http stream, We get
![alt text](Screenshots/7.png)

3. The http request is visible in plain text and the credentials are exposed too.

### HTTPS (port 8443)
1. Applying filter  **tcp.port == 8443 && tls** we get the following
![alt text](Screenshots/8.png)

2. None of the data is human readable and is **TLS encrypted**
![alt text](Screenshots/9.png)

3. **TLS encryption** renders any MiTM attacks completely useless, since the captured data is of no use without the encryption keys.

# Bibliograpy 
## Youtube Videos
- [Understanding HTTPS](https://www.youtube.com/watch?v=j9QmMEWmcfo)
- [HTTP vs HTTPS](https://www.youtube.com/watch?v=WvSVSbGo0wI)
- [Wireshark](https://www.youtube.com/watch?v=qTaOZrDnMzQ&t=682s)
## Claude 
- Writing the python script that hosts the server on Machine 2.

## Conclusion

The Project showed me that HTTP reveals credentials to anyone who can capture the traffic, traffic can easily be captured by anyone and credentials can easily be leaked to everyone, While HTTPS keeps them encrypted, every page that handles login or credentials should be HTTPS.

