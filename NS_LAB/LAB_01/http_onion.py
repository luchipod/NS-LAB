from http.server import BaseHTTPRequestHandler, HTTPServer

token = ""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = (token if self.path == "/claim" else "ok").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        global token
        n = int(self.headers.get("Content-Length", 0))
        token = self.rfile.read(n).decode()
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

HTTPServer(("0.0.0.0", 8090), H).serve_forever()