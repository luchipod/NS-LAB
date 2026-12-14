import socket
import json
from urllib.parse import urlparse, parse_qs

HOST = "0.0.0.0"
PORT = 8080

notes = {}
next_note_id = 1

def http_response(status_code, body, content_type="text/plain; charset=utf-8"):
    reasons = {
        200: "OK",
        201: "Created",
        204: "No Content",
        400: "Bad Request",
        404: "Not Found",
        405: "Method Not Allowed",
        415: "Unsupported Media Type"
    }

    reason = reasons.get(status_code, "OK")

    response = (
        f"HTTP/1.1 {status_code} {reason}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    )

    return response.encode("utf-8") + body

def json_response(status_code, obj):
    return http_response(status_code, json.dumps(obj).encode(), "application/json")

def handle_notes(method, path, request_bytes):
    global next_note_id

    head, _, raw_body = request_bytes.partition(b"\r\n\r\n")
    headers = {}
    for h in head.decode("iso-8859-1").split("\r\n")[1:]:
        k, _, v = h.partition(":")
        headers[k.strip().lower()] = v.strip()

    # POST
    if path == "/notes":
        if method != "POST":
            return json_response(405, {"error": "method not allowed"})

        ctype = headers.get("content-type", "").split(";")[0].strip().lower()
        if ctype != "application/json":
            return json_response(415, {"error": "unsupported media type"})

        try:
            data = json.loads(raw_body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return json_response(400, {"error": "malformed json"})

        if not isinstance(data, dict) or not isinstance(data.get("text"), str):
            return json_response(400, {"error": "text must be a string"})

        note_id = next_note_id
        next_note_id += 1
        notes[note_id] = data["text"]
        return json_response(201, {"id": note_id})


    if method not in ("GET", "DELETE"):
        return json_response(405, {"error": "method not allowed"})

    id_part = path[len("/notes/"):]
    if not (id_part.isascii() and id_part.isdigit()): #non numerico, vuoto o con altri "/"
        return json_response(404, {"error": "not found"})

    note_id = int(id_part)
    if note_id not in notes:
        return json_response(404, {"error": "not found"})

    if method == "GET":
        return json_response(200, {"id": note_id, "text": notes[note_id]})

    del notes[note_id]
    return http_response(204, b"")

def handle_request(request_bytes):
    try:
        request_text = request_bytes.decode("iso-8859-1")
        lines = request_text.split("\r\n")

        request_line = lines[0]
        method, target, _ = request_line.split()

        notes_path = urlparse(target).path
        if notes_path == "/notes" or notes_path.startswith("/notes/"):
            return handle_notes(method, notes_path, request_bytes)

        if method != "GET":
            return http_response(405, b"Only GET supported")

        parsed = urlparse(target)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/":
            body = b"<h1>HTTP Server</h1>"
            return http_response(200, body, "text/html")

        if path == "/hello":
            name = query.get("name", ["world"])[0]
            body = f"Hello, {name}!".encode()
            return http_response(200, body)

        if path == "/echo":
            msg = query.get("msg", [""])[0]
            body = json.dumps({"msg": msg}).encode()
            return http_response(200, body, "application/json")

        return http_response(404, b"Page not found")

    except Exception:
        return http_response(400, b"Bad request")

def read_request(client):  #legge header+body completo (usa Content-Length)
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = client.recv(4096)
        if not chunk:
            return data
        data += chunk
    head, _, body = data.partition(b"\r\n\r\n")
    length = 0
    for h in head.split(b"\r\n")[1:]:
        k, _, v = h.partition(b":")
        if k.strip().lower() == b"content-length":
            try:
                length = int(v.strip())
            except ValueError:
                length = 0
    while len(body) < length:
        chunk = client.recv(4096)
        if not chunk:
            break
        body += chunk
    return head + b"\r\n\r\n" + body

def serve():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(5)

        print(f"Listening on http://{HOST}:{PORT}")

        while True:
            client, _ = server.accept()
            with client:
                request = read_request(client) #era client.recv(4096)
                response = handle_request(request)
                client.sendall(response)

if __name__ == "__main__":
    serve()