import socket
import threading

bind_ip = "0.0.0.0"
bind_port = 9001

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((bind_ip, bind_port))
server.listen(5)
store = {}  #dizionario globale
store_lock = threading.Lock()  #protegge l'accesso al dizionario dai thread


def handle_client(client_socket):
    buffer = b""
    while True:

        request = client_socket.recv(1024)
        if not request:
            break
        print(f"Recieved: {request}") #test
        buffer += request
        while b"\n" in buffer: #una riga completa alla volta
            raw, buffer = buffer.split(b"\n", 1)
            line = raw.rstrip(b"\r").decode("ascii", "replace")
            if line == "PING":
                client_socket.send("PONG\n".encode())
                continue
            if line.startswith("ECHO "):
                client_socket.send((line[5:] + "\n").encode())
                continue

            if line == "SET" or line.startswith("SET "):
                parts = line[4:].split(" ", 1) #[chiave, resto della riga]
                if len(parts) == 2 and parts[0] != "" and parts[1] != "":
                    with store_lock:  # AGGIUNTO
                        store[parts[0]] = parts[1]
                    client_socket.send("OK\n".encode())
                else:
                    client_socket.send("ERR\n".encode()) #SET senza chiave o senza valore
                continue
            if line == "GET" or line.startswith("GET "):
                key = line[4:]
                if key == "":
                    client_socket.send("ERR\n".encode()) #GET senza chiave
                else:
                    with store_lock:
                        value = store.get(key)
                    if value is None:
                        client_socket.send("NOT_FOUND\n".encode())
                    else:
                        client_socket.send((value + "\n").encode())
                continue
            client_socket.send("ERR\n".encode())
    client_socket.close()

while True:
    client, addr = server.accept()
    print(f"Accepted connection from: {addr[0]}:{addr[1]}") #test
    client_handler = threading.Thread(target=handle_client, args=(client,))
    client_handler.start()