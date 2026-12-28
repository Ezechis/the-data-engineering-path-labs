"""Ask three old code books which bytes they refuse, and give each of them two names in UTF-8."""

BOOKS = ["cp1252", "mac_roman", "cp437"]


def refuses(book: str, body: bytes) -> str | None:
    """Return the first byte for which this book has no character, or None if it can read everything."""
    try:
        body.decode(book)
    except UnicodeDecodeError as problem:
        return f"{body[problem.start]:02x}"
    return None


for book in BOOKS:
    without = [f"{number:02x}" for number in range(256) if refuses(book, bytes([number]))]
    print(f"{book:<10} has no character for: {' '.join(without) or 'none'}")

for name in ["Adébáyọ̀", "Ọlá"]:
    body = name.encode("utf-8")
    byte = refuses("cp1252", body)
    print(f"{name}, read as cp1252: " + (f"stops at the byte {byte}" if byte else body.decode("cp1252")))
