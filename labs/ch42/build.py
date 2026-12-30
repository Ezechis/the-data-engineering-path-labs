"""Make every table, in an order in which it can be done, and give the new database the old one's name.

    python build.py              make them, and say what is different from the last time
    python build.py --agreed     look first whether everything is there that we have promised to others
"""

import sys
from pathlib import Path

import duckdb

import recipes

OLD, NEW = Path("firm.duckdb"), Path("new.duckdb")
MONEY = "DECIMAL(12, 4)"
TYPES = {"day": "DATE", "quantity": "BIGINT", "deals": "BIGINT", "close": MONEY, "closing_price": MONEY, "price_ngn": MONEY, "central": MONEY}
Content = dict[tuple[str, str], int]             # each column, and one number that stands for all that is in it


def load(database) -> None:
    """Take in the lists as they are. A number of a client is no number, and money is not rounded."""
    for name, headings in recipes.lists().items():
        columns = {heading: TYPES.get(heading, "VARCHAR") for heading in headings}
        database.execute(f"CREATE TABLE {name} AS FROM read_csv('in/{name}.csv', header = true, columns = {columns})")


def make(database, folder: Path = recipes.TABLES) -> list[str]:
    """Make the tables, one after the other. Return their names."""
    done = []
    for table in recipes.order(folder):
        database.execute(f"CREATE TABLE {table} AS {(folder / f'{table}.sql').read_text(encoding='utf-8')}")
        done.append(table)
    return done


def content(database) -> Content:
    """Boil every column down to one number, whatever the order of its rows."""
    found = {}
    for table, name in database.execute("SELECT table_name, column_name FROM duckdb_columns() WHERE NOT internal ORDER BY ALL").fetchall():
        found[table, name] = database.execute(f'SELECT sum(hash("{name}")::HUGEINT) FROM {table}').fetchone()[0]
    return found


def difference(before: Content, after: Content) -> str:
    """Say in one line what is gone, what is new, and what has other numbers in it."""
    def names(columns) -> str:
        return ", ".join(".".join(column) for column in sorted(columns)) or "nothing"
    changed = [column for column in before.keys() & after.keys() if before[column] != after[column]]
    return f"gone: {names(before.keys() - after.keys())}. new: {names(after.keys() - before.keys())}. other numbers: {names(changed)}"


def main(words: list[str]) -> int:
    """Build beside the old one. The old one stays until the new one is complete."""
    NEW.unlink(missing_ok=True)
    try:
        with duckdb.connect(str(NEW)) as database:
            load(database)
            done, after = make(database), content(database)
            if "--agreed" in words:
                from contract import promises_kept
                broken = promises_kept(database)
                if broken:
                    print("\n".join([*broken, "The old tables stay as they are."]))
                    return 1
    except duckdb.Error as trouble:
        print(f"this cannot be made. {str(trouble).splitlines()[0]}\nThe old tables stay as they are.")
        return 1
    print(f"made {len(done)} tables: {', '.join(done)}")
    if OLD.exists():
        with duckdb.connect(str(OLD), read_only=True) as database:
            print(difference(content(database), after))
    NEW.replace(OLD)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
