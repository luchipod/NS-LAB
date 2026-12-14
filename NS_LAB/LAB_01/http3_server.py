import asyncio, ssl, threading
from hashlib import sha256
from http.server import HTTPServer, BaseHTTPRequestHandler
from aioquic.asyncio import serve, QuicConnectionProtocol
from aioquic.h3.connection import H3_ALPN, H3Connection
from aioquic.h3.events import HeadersReceived, DataReceived
from aioquic.quic.configuration import QuicConfiguration

class Https(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"HTTP/1.1" if self.path == "/proto" else b"hello"
        self.send_response(200)
        self.send_header("Alt-Svc", 'h3=":4433"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def https_server():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain('/tmp/cert.pem', '/tmp/key.pem')
    httpd = HTTPServer(("0.0.0.0", 4433), Https)
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()

class Http3(QuicConnectionProtocol):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.h3 = None
        self.streams = {}

    def quic_event_received(self, event):
        if self.h3 is None:
            self.h3 = H3Connection(self._quic)
        for e in self.h3.handle_event(event):
            if isinstance(e, HeadersReceived):
                h = dict(e.headers)
                self.streams[e.stream_id] = [h[b":path"], b""]
            elif isinstance(e, DataReceived):
                self.streams[e.stream_id][1] += e.data
            else:
                continue
            if e.stream_ended:
                path, body = self.streams.pop(e.stream_id)
                if path == b"/hash":
                    out = sha256(body).hexdigest().encode()
                elif path == b"/proto":
                    out = b"HTTP/3"
                else:
                    out = b"hello"
                self.h3.send_headers(e.stream_id, [(b":status", b"200")])
                self.h3.send_data(e.stream_id, out, end_stream=True)
                self.transmit()

async def main():
    config = QuicConfiguration(is_client=False, alpn_protocols=H3_ALPN)
    config.load_cert_chain('/tmp/cert.pem', '/tmp/key.pem')
    await serve("0.0.0.0", 4433, configuration=config, create_protocol=Http3)
    await asyncio.Future()

threading.Thread(target=https_server, daemon=True).start()
asyncio.run(main())