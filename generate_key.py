from cryptography.fernet import Fernet
from pathlib import Path

key_path = Path(__file__).resolve().parent / "secret.key"

if key_path.exists():
    print("[KEY] secret.key already exists. Keeping the existing key.")
else:
    key_path.write_bytes(Fernet.generate_key())
    print("[KEY] secret.key generated. Keep it private; do not upload it.")
