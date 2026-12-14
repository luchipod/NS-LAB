from http.server import HTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
import ssl, json, secrets, threading

sessions = {}

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, obj, cookie=None):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/login":
            return self.reply(404, {})
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            user, password = data["user"], data["password"]
        except Exception:
            return self.reply(400, {})
        if password != "netsec":
            return self.reply(401, {})
        token = secrets.token_hex(16)
        sessions[token] = user
        self.reply(200, {"user": user}, f"session={token}; Secure; HttpOnly")

    def do_GET(self):
        if self.path == "/":
            return self.reply(200, {})
        if self.path != "/me":
            return self.reply(404, {})
        c = SimpleCookie(self.headers.get("Cookie", ""))
        if "session" in c and c["session"].value in sessions:
            return self.reply(200, {"user": sessions[c["session"].value]})
        self.reply(401, {})

class MtlsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/whoami":
            return self.send_error(404)
        subject = self.connection.getpeercert()["subject"]
        body = [v for rdn in subject for k, v in rdn if k == "commonName"][0].encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def serve(port, handler, mtls=False):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile='/tmp/cert.pem', keyfile='/tmp/key.pem')
    if mtls:
        context.load_verify_locations('ca.crt')
        context.verify_mode = ssl.CERT_REQUIRED
    httpd = HTTPServer(("0.0.0.0", port), handler)
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()

threading.Thread(target=serve, args=(8443, Handler), daemon=True).start()
serve(8444, MtlsHandler, mtls=True)