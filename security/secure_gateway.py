import socket
from pathlib import Path
from cryptography.fernet import Fernet

from security.detector import detect_valid_encrypted_message
from security.prevention import block_connection
from monitoring.logger import log_event

BASE_DIR = Path(__file__).resolve().parents[1]
KEY_FILE = BASE_DIR / "secret.key"
HOST = "127.0.0.1"
LISTEN_PORT = 5000
SERVER_PORT = 5001

def start_gateway():
    if not KEY_FILE.exists():
        print("[ERROR] secret.key not found. Run: py generate_key.py")
        return
    cipher = Fernet(KEY_FILE.read_bytes())

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as gateway:
        gateway.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        gateway.bind((HOST, LISTEN_PORT))
        gateway.listen(1)
        print(f"[SECURENET GATEWAY] Monitoring {HOST}:{LISTEN_PORT}")
        client_conn, addr = gateway.accept()

        with client_conn:
            print(f"[DETECTION] Incoming connection from {addr}")
            client_reader = client_conn.makefile("rb")
            try:
                with socket.create_connection((HOST, SERVER_PORT), timeout=10) as server:
                    server_reader = server.makefile("rb")
                    for line in client_reader:
                        token = line.rstrip(b"\r\n")
                        if not detect_valid_encrypted_message(token, cipher):
                            log_event("WARNING", f"Blocked plaintext/invalid message from {addr}")
                            block_connection(client_conn, "plaintext or invalid token detected")
                            break

                        log_event("INFO", f"Valid encrypted message accepted from {addr}")
                        print("[DETECTION] Valid authenticated encrypted message.")
                        server.sendall(token + b"\n")

                        response = server_reader.readline()
                        if not response:
                            break
                        response_token = response.rstrip(b"\r\n")
                        if not detect_valid_encrypted_message(response_token, cipher):
                            log_event("ERROR", "Server response failed authentication check")
                            block_connection(client_conn, "invalid server response")
                            break

                        client_conn.sendall(response_token + b"\n")
            except OSError as exc:
                log_event("ERROR", f"Gateway connection error: {exc}")
                print(f"[GATEWAY ERROR] {exc}")

if __name__ == "__main__":
    start_gateway()
