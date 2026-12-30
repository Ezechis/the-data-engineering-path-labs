"""The landlord's desk for keys that are good for an hour.

    python keys.py lend CARD "2027-03-30 18:00" [--to WHO]     borrow a card. WHO is ada, if nothing is said
    python keys.py open KEY                                    what is written on this key? Anybody may look
    python keys.py ask KEY "2027-03-30 18:40" "DOOR"           try a door with it
    python keys.py change KEY WORD VALUE                       write something else on it, as a thief would

A key is a small text with a seal under it. Only the landlord can make the seal, and it fits only this text.
"""

import json
import sys
from base64 import urlsafe_b64decode, urlsafe_b64encode
from datetime import datetime, timedelta
from hashlib import sha256
from hmac import compare_digest, new

from rights import cards, decide, doors

SEAL = b"only the landlord has this one"        # invented, and it opens nothing outside this lab
GOOD_FOR = timedelta(minutes=60)


def seal(text: str) -> str:
    """Return the seal that belongs under a text. (The method is called HMAC.)"""
    return new(SEAL, text.encode(), sha256).hexdigest()[:12]


def wrap(said: dict) -> str:
    """Write it so that it survives being copied from window to window."""
    return urlsafe_b64encode(json.dumps(said, separators=(",", ":")).encode()).decode()


def read(key: str) -> dict:
    """Return what is written on a key, without asking whether it is true."""
    return json.loads(urlsafe_b64decode(key.split(".")[0]))


def lend(card: str, now: datetime, who: str) -> str:
    """Give out a key, if this person may borrow this card."""
    yes, _ = decide(cards()[who], "sts:AssumeRole", f"arn:aws:iam::123456789012:role/{card}")
    if not yes:
        raise SystemExit(f"NO: {who} may not borrow the card of {card}")
    text = wrap({"card": card, "for": who, "until": f"{now + GOOD_FOR:%Y-%m-%d %H:%M}"})
    return f"{text}.{seal(text)}"


def ask(key: str, now: datetime, door: str) -> str:
    """Try a door. First the seal, then the clock, then the rights."""
    text, _, under = key.partition(".")
    if not compare_digest(under, seal(text)):
        return "NO: this seal does not belong to this text"
    said = read(key)
    if f"{now:%Y-%m-%d %H:%M}" >= said["until"]:
        return f"NO: the key was good until {said['until']}"
    yes, _ = decide(cards()[said["card"]], *doors()[door])
    return f"{'YES' if yes else 'NO'}: {said['card']}, borrowed by {said['for']}"


def main(words: list[str]) -> int:
    """Do what was asked for."""
    match words:
        case ["lend", card, now]:
            print(lend(card, datetime.fromisoformat(now), "ada"))
        case ["lend", card, now, "--to", who]:
            print(lend(card, datetime.fromisoformat(now), who))
        case ["open", key]:
            print(json.dumps(read(key)))
        case ["ask", key, now, door]:
            print(ask(key, datetime.fromisoformat(now), door))
        case ["change", key, word, value]:
            print(f"{wrap(read(key) | {word: value})}.{key.partition('.')[2]}")
        case _:
            print(__doc__)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
