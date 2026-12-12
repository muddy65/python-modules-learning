"""Concurrent Python TCP socket server for lab testing with persisted logging."""

from datetime import datetime, timezone
import json
import logging
import os
import signal
import socket
import sys
import threading

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "9009"))
LOG_DIR = os.environ.get("LOG_DIR", "/var/log/lab_socket")
LOG_FILE = os.path.join(LOG_DIR, "server.log")


def setup_logger() -> logging.Logger:
    """Configure logging to both stdout and a persisted log file."""
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger("lab_socket_server")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)sZ [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
    formatter.converter = lambda *args: datetime.now(timezone.utc).timetuple()

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)

    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)
    return logger


def handle_client(
    conn: socket.socket,
    addr: tuple[str, int],
    logger: logging.Logger,
) -> None:
    """Handle a single TCP client connection, reading newline-delimited messages."""
    peer = f"{addr[0]}:{addr[1]}"
    logger.info("Client connected: %s", peer)
    buffer = b""

    try:
        conn.settimeout(300.0)
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            buffer += chunk
            while b"\n" in buffer:
                raw_line, buffer = buffer.split(b"\n", 1)
                text = raw_line.decode("utf-8", errors="replace").strip()
                if not text:
                    continue
                logger.info("Received from %s: %s", peer, text)
                ack = json.dumps(
                    {
                        "status": "ok",
                        "received_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
                conn.sendall((ack + "\n").encode("utf-8"))

        if buffer.strip():
            text = buffer.decode("utf-8", errors="replace").strip()
            logger.info("Received from %s: %s", peer, text)
            ack = json.dumps(
                {
                    "status": "ok",
                    "received_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            conn.sendall((ack + "\n").encode("utf-8"))
    except TimeoutError:
        logger.info("Client timed out: %s", peer)
    except OSError as exc:
        logger.warning("Socket error from %s: %s", peer, exc)
    finally:
        conn.close()
        logger.info("Client disconnected: %s", peer)


def main() -> None:
    """Start the TCP socket server and accept connections until stopped."""
    logger = setup_logger()
    stop_event = threading.Event()

    def request_shutdown(signum: int, _frame: object) -> None:
        logger.info("Received signal %s, shutting down...", signum)
        stop_event.set()

    signal.signal(signal.SIGINT, request_shutdown)
    signal.signal(signal.SIGTERM, request_shutdown)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((HOST, PORT))
        server_sock.listen(64)
        server_sock.settimeout(1.0)

        logger.info("TCP socket server listening on %s:%d (log file: %s)", HOST, PORT, LOG_FILE)

        while not stop_event.is_set():
            try:
                conn, addr = server_sock.accept()
            except TimeoutError:
                continue
            except OSError as exc:
                if not stop_event.is_set():
                    logger.error("Accept failed: %s", exc)
                break

            worker = threading.Thread(
                target=handle_client,
                args=(conn, addr, logger),
                daemon=True,
            )
            worker.start()

    logger.info("Server stopped.")


if __name__ == "__main__":
    main()
