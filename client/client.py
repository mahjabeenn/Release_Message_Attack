import socket

HOST = "127.0.0.1"
PORT = 5000

def start_client():
    try:
        with socket.create_connection((HOST, PORT), timeout=10) as client:
            print(f"[CLIENT] Connected to {HOST}:{PORT}")
            reader = client.makefile("rb")
            while True:
                message = input("Enter message (type 'exit' to quit): ")
                if message.lower() == "exit":
                    break
                client.sendall(message.encode("utf-8") + b"\n")
                response = reader.readline()
                if not response:
                    print("[CLIENT] Connection closed.")
                    break
                print("[SERVER RESPONSE]", response.decode("utf-8", errors="replace").rstrip())
    except OSError as exc:
        print(f"[CLIENT ERROR] {exc}")

if __name__ == "__main__":
    start_client()
