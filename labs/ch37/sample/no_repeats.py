"""Let a row through only if its number is not the one of the row before."""


def without_repeats(rows):
    last = None
    for row in rows:
        if row["line_no"] != last:
            yield row
        last = row["line_no"]
