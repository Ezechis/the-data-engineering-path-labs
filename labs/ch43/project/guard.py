"""The depot of Chapter 29, with somebody at the door.

    python3 guard.py FOLDER       open the depot in FOLDER. Ctrl+C closes it

depot.py, rights.py and the folder rights/ lie beside this file. When it opens, it writes one key for each card, for
example sender.key. A key is good for an hour. Whoever comes without one, or for something that the card does not
allow, is sent away, and the book of visitors says so.
"""

import os
import sys
from collections.abc import Callable
from hashlib import sha256
from hmac import compare_digest, new
from http.server import ThreadingHTTPServer
from pathlib import Path
from secrets import token_bytes
from threading import Lock
from time import time

from depot import PORT, Depot
from rights import Line, cards, decide

GOOD_FOR = 3600         # seconds
WHAT = {"GET": "s3:GetObject", "HEAD": "s3:GetObject", "PUT": "s3:PutObject", "DELETE": "s3:DeleteObject"}


class Guarded(Depot):
    """Asks for the key first, and looks at the card behind it."""

    seal: bytes
    held: dict[str, list[Line]]

    @classmethod
    def key(cls, card: str, until: int) -> str:
        """Write a key. The last part fits only this card and this time, and only we can make it."""
        text = f"{card}.{until}"
        return f"{text}.{new(cls.seal, text.encode(), sha256).hexdigest()}"

    def refused(self) -> str:
        """Return why this visitor may not do this, or nothing."""
        shown = self.headers.get("Authorization", "").removeprefix("Bearer ")
        card, _, rest = shown.partition(".")
        until = rest.partition(".")[0]
        if not until.isdigit() or not compare_digest(shown.encode(), self.key(card, int(until)).encode()):
            return "no key, or not one of ours"
        if time() >= int(until):
            return f"the key of {card} was good for an hour, and that is over"
        thing = self.name()
        may, why = decide(self.held[card], WHAT[self.command] if "/" in thing else "s3:ListBucket", f"arn:aws:s3:::{thing}")
        return "" if may else f"{card} may not: {why}"

    def let_in(self, do: Callable[[], None]) -> None:
        """Do what was asked, if the card allows it."""
        if why := self.refused():
            self.body()                             # take what was brought, and throw it away
            return self.answer(403, f"{why}\n".encode())
        do()

    def do_GET(self) -> None:
        self.let_in(super().do_GET)

    do_HEAD = do_GET

    def do_PUT(self) -> None:
        self.let_in(super().do_PUT)

    def do_DELETE(self) -> None:
        self.let_in(super().do_DELETE)


def open_guarded(folder: Path, home: Path, port: int = PORT) -> ThreadingHTTPServer:
    """Return a depot with a guard. The seal is new each time, and is written down nowhere."""
    (folder / "things").mkdir(parents=True, exist_ok=True)
    here = type("Here", (Guarded,), {"folder": folder, "lock": Lock(), "seal": token_bytes(32), "held": cards(home)})
    return ThreadingHTTPServer(("127.0.0.1", port), here)


def write_keys(depot: ThreadingHTTPServer, into: Path) -> None:
    """Write one key for each card. Only we may read the files."""
    here: type[Guarded] = depot.RequestHandlerClass     # type: ignore[assignment]
    for card in here.held:
        file = into / f"{card}.key"
        file.unlink(missing_ok=True)
        with os.fdopen(os.open(file, os.O_WRONLY | os.O_CREAT, 0o600), "w", encoding="utf-8") as out:
            out.write(here.key(card, int(time()) + GOOD_FOR))


if __name__ == "__main__":
    beside = Path(__file__).resolve().parent
    guarded = open_guarded(Path(sys.argv[1]), beside / "rights")
    write_keys(guarded, beside)
    print(f"the depot is open: http://127.0.0.1:{guarded.server_port}. The keys beside this program are good for an hour")
    try:
        guarded.serve_forever()
    except KeyboardInterrupt:
        print("closed")
