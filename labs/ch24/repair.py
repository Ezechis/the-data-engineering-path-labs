"""Put a text right that was read with the wrong code book, and then saved."""

from pathlib import Path

spoilt = Path("data/garbled.txt").read_text(encoding="utf-8").strip()
print("spoilt:  ", spoilt)
the_bytes = spoilt.encode("cp1252")
print("bytes:   ", the_bytes[:7].hex(" "))
print("repaired:", the_bytes.decode("utf-8"))
