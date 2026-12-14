from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent / "monitoring" / "security_events.log"

def show_logs():
    print("\n========== SECURENET SECURITY LOGS ==========")
    if not LOG_FILE.exists():
        print("No log file yet. Run the protected communication test first.")
        return
    content = LOG_FILE.read_text(encoding="utf-8", errors="replace")
    print(content if content.strip() else "No events recorded yet.")

def main():
    while True:
        print("\n========== SECURENET ==========")
        print("1. View security logs")
        print("2. Show normal communication commands")
        print("3. Show attack simulation commands")
        print("4. Show protected mode commands")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_logs()
        elif choice == "2":
            print("\nTerminal 1: py server/server.py 5000")
            print("Terminal 2: py client/client.py")
        elif choice == "3":
            print("\nTerminal 1: py server/server.py 5001")
            print("Terminal 2: py attack/attacker.py")
            print("Terminal 3: py client/client.py")
        elif choice == "4":
            print("\nTerminal 1: py security/secure_server.py")
            print("Terminal 2: py -m security.secure_gateway")
            print("Terminal 3: py security/secure_client.py")
        elif choice == "5":
            print("Exiting SecureNet.")
            break
        else:
            print("Invalid option. Choose 1-5.")

if __name__ == "__main__":
    main()
