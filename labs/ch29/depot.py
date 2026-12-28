"""A small depot: things with a name, kept behind an address, as Amazon S3 and others offer it.

    python3 depot.py FOLDER       open the depot, and keep everything in FOLDER. Ctrl+C closes it

It speaks the most important words of S3's language, so other people's tools understand it too. It has no
passwords, and it answers only this computer. It is for learning, and for nothing else.
"""

import os
import re
import sys
from datetime import datetime, timezone
from hashlib import md5
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, quote, unquote, urlsplit
from xml.sax.saxutils import escape

PORT = 8929
AT_ONCE = 1000      # A list has at most so many names. For more, ask again.


class Depot(BaseHTTPRequestHandler):
    """Answers one visitor. All of them share the folder, the lock and the visitors' book."""

    protocol_version = "HTTP/1.1"
    wbufsize = -1       # Send the answer in one piece
    folder: Path
    lock = Lock()

    def file_of(self, name: str) -> Path:
        """Where a thing lies. The whole name, slashes included, is the name of ONE file. There are no folders."""
        return self.folder / "things" / quote(name, safe=" =")

    def name(self) -> str:
        return unquote(urlsplit(self.path).path).strip("/")

    def answer(self, code: int, body: bytes = b"", **headers: str) -> None:
        with self.lock, open(self.folder / "visitors.txt", "a", encoding="utf-8") as book:
            book.write(f"{self.command} {self.name()} {code}\n")
        self.send_response(code)
        for word, value in {"Content-Length": str(len(body)), **headers}.items():
            self.send_header(word.replace("_", "-"), value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_PUT(self) -> None:
        """Take a thing in, whole. With 'If-None-Match: *', only if nothing has this name yet."""
        body = self.body()
        file = self.file_of(self.name())
        with self.lock:
            taken = file.exists() and self.headers.get("If-None-Match") == "*"
            if not taken:
                part = file.with_name(file.name + ".part")
                part.write_bytes(body)
                os.replace(part, file)
        if taken:
            return self.answer(412, b"There is something with this name already.\n")
        self.answer(200, ETag=f'"{md5(body).hexdigest()}"')

    def do_GET(self) -> None:
        """Hand a thing out, or the part of it that was asked for. Without a name: a list."""
        if "/" not in self.name():
            return self.answer(200, self.list().encode(), Content_Type="application/xml")
        try:
            body = self.file_of(self.name()).read_bytes()
        except FileNotFoundError:
            return self.answer(404, b"There is nothing with this name.\n")
        about = {"ETag": f'"{md5(body).hexdigest()}"', "Accept-Ranges": "bytes"}
        part = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if not part or not any(part.groups()):
            return self.answer(200, body, **about)
        first, last = part.groups()
        start = int(first) if first else max(len(body) - int(last), 0)
        end = min(int(last), len(body) - 1) if first and last else len(body) - 1
        self.answer(206, body[start:end + 1], Content_Range=f"bytes {start}-{end}/{len(body)}", **about)

    do_HEAD = do_GET

    def do_DELETE(self) -> None:
        self.file_of(self.name()).unlink(missing_ok=True)
        self.answer(204)

    def body(self) -> bytes:
        """Read what the visitor has brought: in one piece, or in pieces that each say how long they are."""
        if "chunked" not in self.headers.get("Transfer-Encoding", self.headers.get("Content-Encoding", "")):
            return self.rfile.read(int(self.headers.get("Content-Length", 0)))
        pieces = []
        while size := int(self.rfile.readline().split(b";")[0], 16):
            pieces.append(self.rfile.read(size))
            self.rfile.readline()
        while self.rfile.readline().strip():
            pass
        return b"".join(pieces)

    def list(self) -> str:
        """All names that begin in a certain way. With a delimiter, names are cut off after it, and shown once."""
        asked = {word: values[0] for word, values in parse_qs(urlsplit(self.path).query).items()}
        beginning, cut_at = asked.get("prefix", ""), asked.get("delimiter")
        after = asked.get("continuation-token", asked.get("start-after", ""))
        found: dict[str, Path | None] = {}
        for file in (self.folder / "things").iterdir():
            bucket, _, name = unquote(file.name).partition("/")
            if bucket != self.name() or not name.startswith(beginning) or file.suffix == ".part":
                continue
            rest = name[len(beginning):]
            if cut_at and cut_at in rest:
                found[beginning + rest.split(cut_at)[0] + cut_at] = None
            else:
                found[name] = file
        names = sorted(name for name in found if name > after)
        lines = [self.entry(name, found[name]) for name in names[:AT_ONCE]]
        more = f"<NextContinuationToken>{escape(names[AT_ONCE - 1])}</NextContinuationToken>\n" if len(names) > AT_ONCE else ""
        return (f'<?xml version="1.0" encoding="UTF-8"?>\n<ListBucketResult>\n<Name>{self.name()}</Name>\n<Prefix>{escape(beginning)}</Prefix>\n'
                f"<KeyCount>{len(lines)}</KeyCount>\n<IsTruncated>{'true' if more else 'false'}</IsTruncated>\n{more}{''.join(lines)}</ListBucketResult>\n")

    @staticmethod
    def entry(name: str, file: Path | None) -> str:
        if file is None:
            return f"<CommonPrefixes><Prefix>{escape(name)}</Prefix></CommonPrefixes>\n"
        body, when = file.read_bytes(), datetime.fromtimestamp(file.stat().st_mtime, timezone.utc)
        return (f"<Contents><Key>{escape(name)}</Key><Size>{len(body)}</Size><ETag>&quot;{md5(body).hexdigest()}&quot;</ETag>"
                f"<LastModified>{when:%Y-%m-%dT%H:%M:%S.000Z}</LastModified></Contents>\n")

    def log_message(self, *words: object) -> None:
        """Say nothing in the terminal. The visitors' book has it all."""


def open_depot(folder: Path, port: int = PORT) -> ThreadingHTTPServer:
    """Return a depot that is ready to serve."""
    (folder / "things").mkdir(parents=True, exist_ok=True)
    return ThreadingHTTPServer(("127.0.0.1", port), type("Here", (Depot,), {"folder": folder, "lock": Lock()}))


if __name__ == "__main__":
    depot = open_depot(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else PORT)
    print(f"the depot is open: http://127.0.0.1:{depot.server_port}")
    try:
        depot.serve_forever()
    except KeyboardInterrupt:
        print("closed")
