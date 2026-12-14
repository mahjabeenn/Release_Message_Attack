import socket
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

BASE_DIR = Path(__file__).resolve().parents[1]
KEY_FILE = BASE_DIR / "secret.key"
HOST = "127.0.0.1"
PORT = 5001

def start_server():
    if not KEY_FILE.exists():
        print("[ERROR] secret.key not found. Run: py generate_key.py")
        return
    cipher = Fernet(KEY_FILE.read_bytes())


    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(1)
        print(f"[SECURE SERVER] Listening on {HOST}:{PORT}")
        conn, addr = server.accept()
        with conn:
            print(f"[SECURE SERVER] Protected connection from {addr}")
            reader = conn.makefile("rb")
            for line in reader:
                token = line.rstrip(b"\r\n")
                try:
                    message = cipher.decrypt(token).decode("utf-8")
                except (InvalidToken, UnicodeDecodeError):
                    print("[SECURE SERVER] REJECTED invalid encrypted message.")
                    break
                print(f"[SECURE SERVER] Authenticated message received: {message}")
                reply = cipher.encrypt(b"Secure message received")
                conn.sendall(reply + b"\n")
        print("[SECURE SERVER] Connection closed.")

if __name__ == "__main__":
    start_server()
