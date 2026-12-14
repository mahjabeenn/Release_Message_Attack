import socket
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

BASE_DIR = Path(__file__).resolve().parents[1]
KEY_FILE = BASE_DIR / "secret.key"
HOST = "127.0.0.1"
PORT = 5000

def start_client():
    if not KEY_FILE.exists():
        print("[ERROR] secret.key not found. Run: py generate_key.py")
        return
    cipher = Fernet(KEY_FILE.read_bytes())

    try:
        with socket.create_connection((HOST, PORT), timeout=10) as client:
            print(f"[SECURE CLIENT] Connected to SecureNet gateway {HOST}:{PORT}")
            reader = client.makefile("rb")
            while True:
                message = input("Enter message (type 'exit' to quit): ")
                if message.lower() == "exit":
                    break
                token = cipher.encrypt(message.encode("utf-8"))
                client.sendall(token + b"\n")
                response = reader.readline()
                if not response:
                    print("[SECURE CLIENT] Connection closed.")
                    break
                response = response.rstrip(b"\r\n")
                try:
                    print("[SERVER RESPONSE]", cipher.decrypt(response).decode("utf-8"))
                except InvalidToken:
                    print("[SECURE CLIENT] ERROR: response authentication failed.")
                    break
    except OSError as exc:
        print(f"[SECURE CLIENT ERROR] {exc}")

if __name__ == "__main__":
    start_client()
