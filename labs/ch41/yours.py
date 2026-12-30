"""Look at your own watch: a folder with came.csv, check.sql and page.md.

    python yours.py ~/naija-markets/mine/watch41

came.csv has a column came_at: when did the thing come that should come again and again? The check is asked
at each of those moments, and at two more. It never changes your files.
"""

import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import duckdb

WORDS = ["about", "tell", "who minds", "page"]


def rings(database: duckdb.DuckDBPyConnection, sql: str, now: datetime) -> bool:
    """Would the check ring at that moment? It sees only what had come by then."""
    database.execute(f"CREATE OR REPLACE VIEW came AS SELECT * FROM everything WHERE came_at <= TIMESTAMP '{now}'")
    return bool(database.execute(sql, {"now": now}).fetchall())


def look(folder: Path) -> list[tuple[bool, str]]:
    """Return what is good, and what is not."""
    sql = (folder / "check.sql").read_text(encoding="utf-8")
    words = dict(re.findall(r"^-- ([a-z ]+): (.+)$", sql, re.MULTILINE))
    missing = [word for word in WORDS if word not in words]
    said = [(not missing, "the first lines say what, whom to tell, who minds, and which page" if not missing
             else f"the first lines do not say: {', '.join(missing)}")]
    page = folder / words.get("page", "page.md")
    steps = len(re.findall(r"^\d+\. ", page.read_text(encoding="utf-8"), re.MULTILINE)) if page.exists() else 0
    said.append((steps >= 3, f"{page.name} has {steps} numbered steps" + (", and somebody who is half asleep needs three or more" if steps < 3 else "")))

    with duckdb.connect() as database:
        database.execute("CREATE TABLE everything AS SELECT * FROM read_csv($file)", {"file": str(folder / "came.csv")})
        came = [moment for moment, in database.execute("SELECT came_at FROM everything ORDER BY came_at").fetchall()]
        if len(came) < 10:
            return [*said, (False, f"came.csv has {len(came)} lines, and it should have ten or more")]
        longest = max(later - earlier for earlier, later in zip(came, came[1:], strict=False))
        said.append((not rings(database, sql, came[-1] + timedelta(minutes=10)), "it is silent ten minutes after the last one"))
        said.append((rings(database, sql, came[-1] + 5 * longest), "it rings when nothing has come for five times the longest pause"))
        often = sum(rings(database, sql, later - timedelta(minutes=1)) for later in came[1:])
        said.append((often <= len(came) // 10, f"in the past it would have rung {often} times in {len(came) - 1}, and each time the thing came by itself"))
    return said


def main(words: list[str]) -> int:
    """Look at the folder, and say what was found."""
    said = look(Path(words[0]).expanduser())
    for good, what in said:
        print(f"{'good ' if good else 'look '} {what}")
    print("Now give the page to somebody else, and watch them follow it." if all(good for good, _ in said) else "Something is still missing.")
    return 0 if all(good for good, _ in said) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
