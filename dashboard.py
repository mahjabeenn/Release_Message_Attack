
import streamlit as st
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

from security.detector import detect_valid_encrypted_message
from monitoring.logger import log_event

# ---------------- CONFIGURATION ----------------

BASE_DIR = Path(__file__).resolve().parent
KEY_FILE = BASE_DIR / "secret.key"
LOG_FILE = BASE_DIR / "monitoring" / "security_events.log"

st.set_page_config(
    page_title="SecureNet Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

if "events" not in st.session_state:
    st.session_state.events = []

if "attacks" not in st.session_state:
    st.session_state.attacks = 0

if "blocked" not in st.session_state:
    st.session_state.blocked = 0

if "accepted" not in st.session_state:
    st.session_state.accepted = 0


def add_event(message, level="INFO"):
    st.session_state.events.insert(
        0, {"message": message, "level": level}
    )
    log_event(level, message)


def get_cipher():
    if not KEY_FILE.exists():
        return None
    return Fernet(KEY_FILE.read_bytes())


# ---------------- SIDEBAR ----------------

st.sidebar.title("🛡️ SecureNet")
st.sidebar.caption("Network Security Monitoring Platform")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Security Lab", "Security Logs"]
)

st.sidebar.divider()
st.sidebar.markdown("### Protection Status")

if KEY_FILE.exists():
    st.sidebar.success("Encryption key available")
else:
    st.sidebar.error("Encryption key missing")
    st.sidebar.code("py generate_key.py")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("🛡️ SecureNet Dashboard")
    st.caption(
        "Monitoring and Protection Against "
        "Release of Message Contents Attacks"
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Attack Attempts",
        st.session_state.attacks
    )

    col2.metric(
        "Blocked Messages",
        st.session_state.blocked
    )

    col3.metric(
        "Accepted Messages",
        st.session_state.accepted
    )

    col4.metric(
        "Encryption",
        "Fernet" if KEY_FILE.exists() else "Unavailable"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("🔍 Security Monitoring")
        st.info(
            "SecureNet checks incoming messages "
            "for valid authenticated encryption."
        )

    with right:
        st.subheader("🔐 Protection System")
        st.success(
            "Invalid or plaintext messages can be "
            "rejected before reaching the protected server."
        )

    st.divider()

    st.subheader("Recent Security Events")

    if st.session_state.events:
        for event in st.session_state.events[:5]:
            if event["level"] == "WARNING":
                st.warning(event["message"])
            elif event["level"] == "ERROR":
                st.error(event["message"])
            else:
                st.success(event["message"])
    else:
        st.caption("No security events yet. Run a test in Security Lab.")


# ---------------- SECURITY LAB ----------------

elif page == "Security Lab":

    st.title("🧪 Security Testing Lab")
    st.caption("Test normal, vulnerable and protected communication.")

    mode = st.selectbox(
        "Select Testing Mode",
        [
            "Normal Communication",
            "Attack Simulation",
            "Detection & Prevention",
            "Secure Communication"
        ]
    )

    message = st.text_input(
        "Enter a test message",
        placeholder="Example: Hello SecureNet!"
    )

    st.divider()

    if st.button("▶ Run Security Test", type="primary"):

        if not message.strip():
            st.warning("Please enter a message first.")

        else:
            cipher = get_cipher()

            if mode == "Normal Communication":

                st.info("Normal communication without encryption.")

                st.write("Client:", message)
                st.success("Server received the plaintext message.")

                add_event(
                    "Normal plaintext communication completed."
                )

            elif mode == "Attack Simulation":

                st.warning("Release of Message Contents Attack")

                st.write("Client sent:", message)

                st.error(
                    f"Attacker intercepted plaintext: {message}"
                )

                st.write("Real server received:", message)

                st.session_state.attacks += 1

                add_event(
                    "Plaintext message intercepted by attacker.",
                    "WARNING"
                )

            elif mode == "Detection & Prevention":

                if cipher is None:
                    st.error("Encryption key missing. Run py generate_key.py")
                else:
                    st.write("Incoming message:", message)

                    # Simulate an insecure plaintext message
                    incoming_data = message.encode("utf-8")

                    valid = detect_valid_encrypted_message(
                        incoming_data, cipher
                    )

                    if valid:
                        st.success("Valid encrypted message detected.")
                    else:
                        st.error("Plaintext / invalid message detected!")
                        st.warning("SecureNet blocked the message.")

                        st.session_state.attacks += 1
                        st.session_state.blocked += 1

                        add_event(
                            "Plaintext message detected and blocked.",
                            "WARNING"
                        )

            elif mode == "Secure Communication":

                if cipher is None:
                    st.error("Encryption key missing. Run py generate_key.py")
                else:
                    # Client encrypts message
                    encrypted = cipher.encrypt(
                        message.encode("utf-8")
                    )

                    st.write("Client message:", message)

                    with st.expander("View encrypted data"):
                        st.code(encrypted.decode("utf-8"))

                    # Gateway validates encrypted message
                    valid = detect_valid_encrypted_message(
                        encrypted, cipher
                    )

                    if valid:
                        st.success("Gateway: Valid encrypted message accepted.")

                        # Server decrypts message
                        decrypted = cipher.decrypt(encrypted).decode("utf-8")

                        st.success("Server successfully received the message.")
                        st.write("Server message:", decrypted)

                        # Server encrypts response
                        response = cipher.encrypt(
                            b"Secure message received"
                        )

                        client_response = cipher.decrypt(
                            response
                        ).decode("utf-8")

                        st.info("Client response: " + client_response)

                        st.session_state.accepted += 1

                        add_event(
                            "Authenticated encrypted message accepted."
                        )

                    else:
                        st.error("Message rejected.")

    st.divider()

    st.caption(
        "Educational demonstration: dashboard tests the same "
        "Fernet detection logic locally. Socket-based attack "
        "demonstration remains available in the separate attack module."
    )


# ---------------- SECURITY LOGS ----------------

elif page == "Security Logs":

    st.title("📋 Security Event Logs")
    st.caption("Recorded SecureNet security activities.")

    if LOG_FILE.exists():
        log_content = LOG_FILE.read_text(
            encoding="utf-8",
            errors="replace"
        )

        if log_content.strip():
            st.code(log_content, language="text")
        else:
            st.info("No logs recorded yet.")
    else:
        st.info("Log file will be created after the first security event.")

    if st.button("Refresh Logs"):
        st.rerun()

    st.divider()

    st.subheader("Current Session Events")

    if st.session_state.events:
        for event in st.session_state.events:
            st.write(
                f'{event["level"]}: {event["message"]}'
            )
    else:
        st.caption("No events in this session yet.")
