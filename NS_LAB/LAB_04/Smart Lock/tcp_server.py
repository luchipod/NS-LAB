import socket
import zlib

KEYSTREAM = bytes.fromhex("9913e687207099db1981ee")

def build_frame(challenge: bytes, counter: int) -> bytes:
    lo = counter & 0xff
    hi = (counter >> 8) & 0xff
    plaintext = bytes([0x01, lo, hi]) + challenge
    crc = zlib.crc32(plaintext) & 0xffffffff
    plaintext += crc.to_bytes(4, "little")
    return bytes(p ^ k for p, k in zip(plaintext, KEYSTREAM))

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 9101))
server.listen(1)

counter = 851

while True:
    client, addr = server.accept()
    line = client.recv(1024).decode().strip()
    print(f"[+] {line}")

    challenge = bytes.fromhex(line.split()[2])
    counter += 1
    frame = build_frame(challenge, counter)

    client.send(f"WRITE 0x002d {frame.hex()}\n".encode())
    print(f"[+] {client.recv(1024)}")
    client.close()
