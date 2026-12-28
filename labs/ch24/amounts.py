"""Read an amount as somebody has written it, or say why not.

    python3 amounts.py        shows what becomes of ten amounts
"""

import re
from decimal import Decimal

NOTHING = {"", "-", "\u2013", "\u2014"}  # no value: a hyphen, and the two longer dashes of a printer
PRINTED_MINUS = "\u2212"                 # looks like a hyphen, and is another character
THOUSANDS = {".": ",", ",": "."}         # what stands before the kobo, and so what stands between thousands


def read_amount(written, decimal_mark="."):
    """Return the amount, or None if there is only a dash. Refuse everything else."""
    text = written.strip().replace(PRINTED_MINUS, "-")
    if text in NOTHING:
        return None
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1]
    between = THOUSANDS[decimal_mark]
    whole = f"([0-9]+|[0-9]{{1,3}}([{between}][0-9]{{3}})+)"
    if not re.fullmatch(f"-?₦?{whole}([{decimal_mark}][0-9]+)?", text):
        raise ValueError(f"{written!r} is not an amount")
    return Decimal(text.replace("₦", "").replace(between, "").replace(decimal_mark, "."))


def main():
    """Read each amount twice: with a point before the kobo, and with a comma."""
    tries = ["₦1,548.20", "1.548,20", "1,234", "(0.15)", "\u22120.40", "-0.40", "-", "\u2013", "1,23,000", "7.5O"]
    print(f"{'written':<12} {'point':<10} comma")
    for written in tries:
        answers = []
        for mark in ".", ",":
            try:
                answers.append(str(read_amount(written, mark)))
            except ValueError:
                answers.append("refused")
        print(f"{written:<12} {answers[0]:<10} {answers[1]}")


if __name__ == "__main__":
    main()
