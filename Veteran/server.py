import json
import os
import socket
import threading
from datetime import datetime, timezone

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "9090"))
LOG_DIR = os.environ.get("LOG_DIR", "/var/log/lab_socket")
LOG_FILE = os.path.join(LOG_DIR, "events.jsonl")


def write_log(record: dict) -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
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
            entry = {"timestamp": ts, "peer_ip": addr[0], "raw": raw}
            try:
                parsed = json.loads(raw)
                entry["data"] = parsed
                machine = parsed.get("machine", "unknown")
                ip = parsed.get("host_ip", addr[0])
                ev = parsed.get("event", "msg")
                msg = parsed.get("message", "")
                if ev == "done":
                    print(
                        f"[{ts}] [{machine} @ {ip}] DONE: {msg} | "
                        f"user={parsed.get('username')} pass={parsed.get('password')} port={parsed.get('port')}",
                        flush=True,
                    )
                else:
                    print(f"[{ts}] [{machine} @ {ip}] [{ev.upper()}] {msg}", flush=True)
            except json.JSONDecodeError:
                print(f"[{ts}] [{addr[0]}] {raw}", flush=True)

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