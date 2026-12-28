"""Leave the half line where it is, and write on behind it."""

from pathlib import Path

from book import Book, line_for

PATH = Path("work/broken.book")

if __name__ == "__main__":
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_bytes(line_for("0004127", "82000.00") + line_for("0004127", "150000.00")[:-6])
    with open(PATH, "ab") as file:                      # nobody cuts the half line off
        file.write(line_for("0000815", "19500.50"))
    print(PATH.read_text(encoding="utf-8"), end="")
    book = Book(PATH)
    print("0000815 has", book.get("0000815"))
    book.close()
