import socket
import sys

HOST = "127.0.0.1"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(1)
        print(f"[SERVER] Listening on {HOST}:{PORT}")
        conn, addr = server.accept()
        with conn:
            print(f"[SERVER] Connected by {addr}")
            reader = conn.makefile("rb")
            for data in reader:
                message = data.decode("utf-8", errors="replace").rstrip("\r\n")
                print(f"[SERVER] Received: {message}")
                conn.sendall(b"Message received\n")
        print("[SERVER] Connection closed.")

if __name__ == "__main__":
    start_server()
