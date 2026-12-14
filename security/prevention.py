def block_connection(connection, reason: str):
    """Close a connection after an insecure/invalid message is detected."""
    try:
        connection.sendall(b"BLOCKED: insecure or invalid message\n")
    except OSError:
        pass
    try:
        connection.shutdown(2)
    except OSError:
        pass
    connection.close()
    print(f"[PREVENTION] Connection blocked: {reason}")
