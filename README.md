# SecureNet – Network Security Monitoring and Protection Platform

A small educational Python project demonstrating **Release of Message Contents** and protecting messages with Fernet authenticated encryption.

## Requirements
- Python 3.10+
- `cryptography`

Install:
```powershell
py -m pip install -r requirements.txt
```

Generate the shared key once:
```powershell
py generate_key.py
```
Keep `secret.key` private. Do not upload it to GitHub or share it.

## Run from the project root

### A. Normal communication (no attack)
Terminal 1:
```powershell
py server/server.py 5000
```
Terminal 2:
```powershell
py client/client.py
```

### B. Release of Message Contents attack
Terminal 1 – real server:
```powershell
py server/server.py 5001
```
Terminal 2 – attacker proxy:
```powershell
py attack/attacker.py
```
Terminal 3 – client:
```powershell
py client/client.py
```
The client connects to port 5000 (attacker). The attacker prints the plaintext message and forwards it to the real server on port 5001.

### C. Protected communication with detection and prevention
Terminal 1 – protected server:
```powershell
py security/secure_server.py
```
Terminal 2 – SecureNet gateway:
```powershell
py -m security.secure_gateway
```
Terminal 3 – secure client:
```powershell
py security/secure_client.py
```
The gateway validates the Fernet token before forwarding it. Plaintext or invalid data is rejected and logged. Valid encrypted data is forwarded without printing the message contents.

### D. View security logs
```powershell
py main.py
```
Choose option 1 to view logs, or open `monitoring/security_events.log`.

## What this demonstrates
- Attack: plaintext message contents can be read by an intercepting proxy.
- Detection: the gateway checks whether incoming data is a valid authenticated Fernet token.
- Prevention: invalid/plaintext data is blocked before reaching the protected server.
- Monitoring: security events are recorded in a log file.

## Important limitations
- This is a controlled localhost educational demonstration, not a production firewall or general-purpose IDS.
- Fernet is application-level authenticated encryption, not TLS. The client, gateway and server share one secret key. Anyone who obtains `secret.key` can decrypt messages and create valid tokens.
- The gateway is trusted and has access to the shared key for validation.
- This demo handles one client at a time and uses newline-delimited messages.
- The proxy can still observe connection metadata and can drop or delay traffic.
