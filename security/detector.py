from cryptography.fernet import InvalidToken

def detect_valid_encrypted_message(data: bytes, cipher) -> bool:
    """Return True only if data is a valid Fernet-authenticated token."""
    try:
        cipher.decrypt(data)
        return True
    except (InvalidToken, ValueError, TypeError):
        return False
