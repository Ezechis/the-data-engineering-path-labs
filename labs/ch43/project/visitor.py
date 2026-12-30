"""Go to a depot from Python. Every method is one visit, or a few. If DEPOT_KEY is set, the key goes along."""

import os
import re
from html import unescape
from http.client import HTTPConnection
from urllib.parse import quote, urlencode, urlsplit

ADDRESS = os.environ.get("DEPOT", "http://127.0.0.1:8929")


class NameTaken(Exception):
    """Something was to be put down only if the name was free, and it was not."""


class Visitor:
    """Somebody who goes to one bucket of a depot, and counts the visits."""

    def __init__(self, bucket: str, address: str = ADDRESS) -> None:
        self.bucket, self.line = bucket, HTTPConnection(urlsplit(address).netloc, timeout=60)
        self.visits, self.bytes = 0, 0
        self.size: dict[str, int] = {}      # how large a thing is, if we have had a part of it

    def go(self, how: str, name: str, body: bytes | None = None, headers: dict | None = None, asked: str = "") -> bytes:
        """Make one visit, and return what we were given."""
        self.visits += 1
        key = {"Authorization": f"Bearer {os.environ['DEPOT_KEY']}"} if "DEPOT_KEY" in os.environ else {}
        self.line.request(how, quote(f"/{self.bucket}/{name}") + asked, body, (headers or {}) | key)
        answer = self.line.getresponse()
        given = answer.read()
        if answer.status == 412:
            raise NameTaken(name)
        if answer.status == 403:
            raise SystemExit(f"REFUSED at the door of {self.bucket}: {given.decode().strip()}")
        if answer.status >= 400:
            raise OSError(f"{how} {name}: {answer.status} {answer.reason}")
        if answer.status == 206:
            self.size[name] = int(answer.headers["Content-Range"].split("/")[1])
        self.bytes += len(given)
        return given

    def put(self, name: str, body: bytes, only_if_free: bool = False) -> None:
        self.go("PUT", name, body, {"If-None-Match": "*"} if only_if_free else {})

    def get(self, name: str, part: str = "") -> bytes:
        """Fetch a thing, or a part of it: '0-99' is the first hundred bytes, and '-8' the last eight."""
        return self.go("GET", name, headers={"Range": f"bytes={part}"} if part else {})

    def delete(self, name: str) -> None:
        self.go("DELETE", name)

    def names(self, beginning: str = "", cut_at: str = "") -> list[str]:
        """Return all names that begin like this. A list has at most a thousand, so there may be several."""
        found: list[str] = []
        asked = {"list-type": "2", "prefix": beginning, **({"delimiter": cut_at} if cut_at else {})}
        while True:
            page = self.go("GET", "", asked="?" + urlencode(asked)).decode()
            found += [unescape(name) for name in re.findall(r"<(?:Key|CommonPrefixes><Prefix)>(.*?)</", page)]
            more = re.search(r"<NextContinuationToken>(.*?)</", page)
            if not more:
                return found
            asked["continuation-token"] = unescape(more[1])
