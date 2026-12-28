"""Hold a file against what was agreed about it. Let it in, or refuse it and say why.

    python3 agree.py AGREEMENT FILE [COPY]

AGREEMENT is a .json file with a line for each column. FILE is .csv, .json or .parquet. If it fits, and
you name a COPY, the agreed columns go there, as Parquet and with the agreed types. If it does not fit,
nothing is written, and the exit code is 1.
"""

import json
import sys
from pathlib import Path

import duckdb

READ = {
    ".csv": "read_csv(?, delim = ',', header = true, all_varchar = true)",
    ".json": "read_json(?)",
    ".parquet": "read_parquet(?)",
}
NUMBERS = ("DECIMAL", "INTEGER", "BIGINT")
WIDE = "DECIMAL(38,10)"  # room enough to see whether a smaller box has lost something


def does_not_fit(name: str, rule: dict) -> str:
    """Return SQL that is true for a value which is not what was agreed."""
    value = f'TRY_CAST("{name}" AS {rule["type"]})'
    wrong = [f"{value} IS NULL"]
    if rule["type"].startswith(NUMBERS):
        wrong.append(f'{value} IS DISTINCT FROM TRY_CAST("{name}" AS {WIDE})')
    if "looks_like" in rule:
        wrong.append(f"""NOT regexp_full_match("{name}", '{rule["looks_like"]}')""")
    return f'"{name}" IS NOT NULL AND ({" OR ".join(wrong)})'


def names_in(database) -> list[str]:
    """Return the columns of the table `came`, which holds the file."""
    return [name for name, *_ in database.execute("DESCRIBE came").fetchall()]


def compare(database, columns: dict) -> tuple[list[str], list[str]]:
    """Hold the table `came` against the agreement. Return what is new, and what is wrong."""
    here = names_in(database)
    news = [f"{name} is new. Nobody has agreed to it, so it stays behind" for name in here if name not in columns]
    wrong = [] if database.execute("SELECT count(*) FROM came").fetchone()[0] else ["there are no lines"]
    for name, rule in columns.items():
        if name not in here:
            if not rule.get("may_be_missing"):
                wrong.append(f"{name} is missing")
            continue
        bad = does_not_fit(name, rule)
        blanks, others, example = database.execute(f"""
            SELECT count(*) - count("{name}"), count(*) FILTER ({bad}), min("{name}") FILTER ({bad})
            FROM came""").fetchone()
        if blanks and not rule.get("may_be_blank"):
            wrong.append(f"{name} is blank in {blanks} of the lines")
        if others:
            agreed = " like ".join([rule["type"], *([rule["looks_like"]] if "looks_like" in rule else [])])
            wrong.append(f"{name} is not {agreed} in {others} of the lines, such as '{example}'")
    return news, wrong


def write(database, columns: dict, copy: str) -> None:
    """Write the agreed columns as Parquet, with the agreed types. One that is not in the file is blank."""
    here, wanted = names_in(database), []
    for name, rule in columns.items():
        value = f'"{name}"' if name in here else "NULL"
        wanted.append(f'CAST({value} AS {rule["type"]}) AS "{name}"')
    Path(copy).parent.mkdir(parents=True, exist_ok=True)
    database.execute(f"COPY (SELECT {', '.join(wanted)} FROM came) TO '{copy}' (FORMAT parquet)")


def main(agreement: str, file: str, copy: str = "") -> int:
    """Compare, say what was found, and write the copy if all is well. Return the exit code."""
    columns = json.loads(Path(agreement).read_text(encoding="utf-8"))["columns"]
    path = Path(file)
    if not path.is_file():
        print(f"ERROR: there is no file '{file}'", file=sys.stderr)
        return 1
    with duckdb.connect() as database:
        # Everything as text first. Then nothing has been guessed.
        text = f"SELECT COLUMNS('(.*)')::VARCHAR AS '\\1' FROM {READ[path.suffix]}"
        database.execute(f"CREATE TABLE came AS {text}", [file])
        news, wrong = compare(database, columns)
        lines = database.execute("SELECT count(*) FROM came").fetchone()[0]
        print(f"{path.name}: {'REFUSED' if wrong else 'as agreed'}, {lines} lines")
        for sentence in [*wrong, *news]:
            print(f"  {sentence}")
        if copy and not wrong:
            write(database, columns, copy)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
