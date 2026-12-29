"""What most people write first. It remembers every number that has gone by."""


def without_repeats(rows):
    seen = set()
    result = []
    for row in rows:
        if row["line_no"] not in seen:
            seen.add(row["line_no"])
            result.append(row)
    return result
