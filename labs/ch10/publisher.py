"""A publisher of exchange rates that can have a bad day to order.

    python3 publisher.py

It runs on your own computer and answers at http://127.0.0.1:8765. The first word of
the address says how it behaves:

    /rates/2025-01-13.csv     answers properly
    /busy/2025-01-13.csv      says 503 twice, and then answers
    /cut/2025-01-13.csv       promises the whole file, sends some of it, and hangs up
    /slow/2025-01-13.csv      takes three seconds to answer
    /closed/2025-01-13.csv    says 403 to everybody
    /private/2025-01-13.csv   says 401, unless you show the lab's key
    /welcome/2025-01-13.csv   says 200, and sends a page that asks you to sign in
    /list                     every rate it has, as JSON
    /orders                   takes an order, and hangs up before saying so

The rates are invented for teaching. You do not need to understand this file.
"""

import csv
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "source"
PORT = 8765
LAB_KEY = "lab-key-0000"  # not a secret: it opens nothing but this program
SLOW_SECONDS = 3
SIGN_IN = b"<html><body><h1>Welcome!</h1><p>Please sign in to use the internet.</p></body></html>\n"


class Desk(BaseHTTPRequestHandler):
    """Answer one request."""

    protocol_version = "HTTP/1.1"

    def log_message(self, *words: object) -> None:
        """Say nothing here. reply() prints one plain line for each request."""

    def reply(self, status: int, body: bytes, kind: str = "text/plain", send: int | None = None) -> None:
        """Send the status, the headers and the body, or only the first part of the body."""
        self.server.note(self.command, self.path, status)
        self.send_response_only(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body[:send])
        if send is not None:
            self.close_connection = True

    def do_HEAD(self) -> None:
        """Answer a request for the headers only."""
        self.do_GET()

    def do_GET(self) -> None:
        """Answer a request for a file or a list."""
        behaviour, _, name = self.path.split("?")[0].strip("/").partition("/")
        if behaviour == "list":
            self.reply(200, every_rate(), "application/json")
        elif behaviour == "orders":
            self.reply(200, f"{len(self.server.orders)} orders received\n".encode())
        elif behaviour == "closed":
            self.reply(403, b"This is not for you.\n")
        elif behaviour == "private" and self.headers.get("Authorization") != f"Bearer {LAB_KEY}":
            self.reply(401, b"Show your key, please.\n")
        elif behaviour == "busy" and self.is_early():
            self.reply(503, b"The service is busy. Please try again.\n")
        elif behaviour == "welcome":
            self.reply(200, SIGN_IN, "text/html")
        else:
            self.send_file(behaviour, SOURCE / Path(name).name)  # nothing outside the folder

    def do_POST(self) -> None:
        """Write the order down, and hang up without a word."""
        self.server.orders.append(self.path)
        self.server.note("POST", self.path, "written down, and the line went dead")
        self.close_connection = True

    def is_early(self) -> bool:
        """Count the requests for this address. The first two are too early."""
        if self.command == "HEAD":
            return True
        asked = self.server.asked.get(self.path, 0) + 1
        self.server.asked[self.path] = asked
        return asked <= 2

    def send_file(self, behaviour: str, file: Path) -> None:
        """Send a day's file, well or badly."""
        if behaviour not in {"rates", "busy", "cut", "slow", "private"} or not file.is_file():
            self.reply(404, b"There is nothing at this address.\n")
            return
        body = file.read_bytes()
        if behaviour == "slow" and self.command != "HEAD":
            time.sleep(SLOW_SECONDS)
        lines = body.splitlines(keepends=True)
        self.reply(200, body, "text/csv", len(b"".join(lines[:3])) if behaviour == "cut" else None)


class Publisher(ThreadingHTTPServer):
    """The server, with its memory of who has asked for what."""

    daemon_threads = True

    def __init__(self, port: int = PORT, is_quiet: bool = False, address: str = "127.0.0.1") -> None:
        super().__init__((address, port), Desk)
        self.is_quiet = is_quiet
        self.asked: dict[str, int] = {}
        self.orders: list[str] = []

    def note(self, *words: object) -> None:
        """Write a line in the publisher's window."""
        if not self.is_quiet:
            print(*words, flush=True)

    def handle_error(self, request: object, client_address: object) -> None:
        """Say nothing when somebody hangs up on us. That is their right."""


def every_rate() -> bytes:
    """Return every row of every file, as a list in JSON."""
    rows = []
    for file in sorted(SOURCE.glob("*.csv"), reverse=True):
        with file.open(encoding="utf-8", newline="") as opened:
            for row in csv.DictReader(opened):
                rows.append({
                    "id": len(rows) + 1, "currency": row["currency"], "ratedate": row["rate_date"],
                    "buyingrate": row["buying"], "centralrate": row["central"], "sellingrate": row["selling"],
                })
    return json.dumps(rows).encode("utf-8")


def open_in_background() -> Publisher:
    """Start a publisher for a test, at any port that is free."""
    publisher = Publisher(0, is_quiet=True)
    threading.Thread(target=publisher.serve_forever, args=(0.05,), daemon=True).start()
    return publisher


if __name__ == "__main__":
    # In Chapter 11 the publisher runs in a container, and is told to listen at 0.0.0.0.
    address = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    print(f"The publisher is open at http://{address}:{PORT} (Ctrl+C to close)", flush=True)
    try:
        Publisher(address=address).serve_forever()
    except KeyboardInterrupt:
        print("Closed.")
