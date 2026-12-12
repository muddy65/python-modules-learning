import json
import os
import socket
import threading
from datetime import datetime, timezone

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "9009"))
LOG_DIR = os.environ.get("LOG_DIR", "/var/log/lab_socket")
LOG_FILE = os.path.join(LOG_DIR, "events.jsonl")


def write_log(record: dict) -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    print(f"[+] Connected from {addr[0]}:{addr[1]}", flush=True)
    try:
        chunks = []
        while True:
            data = conn.recv(4096)
            if not data:
                break
            chunks.append(data)

        raw = b"".join(chunks).decode("utf-8", errors="replace").strip()
        if raw:
            ts = datetime.now(timezone.utc).isoformat()
            print(f"[{ts}] Payload from {addr[0]}: {raw}", flush=True)
            entry = {"timestamp": ts, "peer_ip": addr[0], "raw": raw}
            try:
                entry["data"] = json.loads(raw)
            except json.JSONDecodeError:
                pass
            write_log(entry)
            conn.sendall(b'{"status":"ok"}\n')
    finally:
        conn.close()


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen()
        print(f"Listening on {HOST}:{PORT}...", flush=True)
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()