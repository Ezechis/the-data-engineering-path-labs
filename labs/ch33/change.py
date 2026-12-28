"""Change something in each of the four models, count the rows, and take everything back.

    python change.py
"""

import sys

import duckdb

DATABASE = "year.duckdb"
CHANGES = {
    "Green Agro gets a sector": {
        "tables": ["UPDATE securities SET sector = 'Consumer goods' WHERE symbol = 'GREENAGRO'"],
        "star": ["UPDATE dim_security SET sector = 'Consumer goods' WHERE symbol = 'GREENAGRO'"],
        "wide": ["UPDATE wide_trades SET sector = 'Consumer goods' WHERE symbol = 'GREENAGRO'"],
        "vault": ["INSERT INTO sat_security VALUES ('GREENAGRO', DATE '2026-12-28', 'Green Agro Plc', 'Consumer goods')"],
    },
    "Each client gets an adviser": {
        "tables": ["CREATE TABLE advisers (client_no VARCHAR, adviser VARCHAR)",
                   "INSERT INTO advisers SELECT client_no, 'Emeka' FROM clients"],
        "star": ["ALTER TABLE dim_client ADD COLUMN adviser VARCHAR", "UPDATE dim_client SET adviser = 'Emeka'"],
        "wide": ["ALTER TABLE wide_trades ADD COLUMN adviser VARCHAR", "UPDATE wide_trades SET adviser = 'Emeka'"],
        "vault": ["CREATE TABLE sat_adviser (client_no VARCHAR, true_from DATE, adviser VARCHAR)",
                  "INSERT INTO sat_adviser SELECT client_no, DATE '2026-12-28', 'Emeka' FROM clients"],
    },
}


def count(database, statements: list[str]) -> tuple[int, int]:
    """Return how many old rows were touched, and how many new ones were written. Nothing stays."""
    touched = written = 0
    database.execute("BEGIN")
    for statement in statements:
        answer = database.execute(statement).fetchone()
        if statement.startswith("UPDATE"):
            touched += answer[0]
        elif statement.startswith("INSERT"):
            written += answer[0]
    database.execute("ROLLBACK")
    return touched, written


def main() -> int:
    """Print what each change costs in each model."""
    with duckdb.connect(DATABASE) as database:
        for what, models in CHANGES.items():
            print(what)
            for model, statements in models.items():
                touched, written = count(database, statements)
                print(f"  {model:<8}{touched:>4} old rows changed {written:>4} new rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
