"""Write the many small papers as a few large ones. Not a single number may change."""

import duckdb
from lake import fingerprint, month_ends, newest, open_lake


def signs(con: duckdb.DuckDBPyConnection) -> dict[str, tuple]:
    """Return a sign for the table as it is today, and for each month-end."""
    return {"today": fingerprint(con)} | {month: fingerprint(con, version) for month, version in month_ends(con).items()}


def count(con: duckdb.DuckDBPyConnection) -> str:
    """Say how many papers today's table is made of."""
    papers, slips = con.execute("SELECT count(*), count(delete_file) FROM ducklake_list_files('firm', 'trades')").fetchone()
    return f"{papers} papers, and {slips} slips that say what is struck out on them"


def main() -> None:
    """Tidy up, and compare everything with what it was before."""
    con = open_lake()
    before = signs(con)
    print("before:", count(con))
    con.execute("CALL ducklake_rewrite_data_files('firm', delete_threshold => 0)")      # papers with something struck out
    con.execute("CALL ducklake_merge_adjacent_files('firm')")                           # and all the small ones
    print("after: ", count(con))
    after = signs(con)
    for name, sign in before.items():
        print(f"  {name:<8}{sign[0]:>6} trades   {'the same' if after[name] == sign else 'DIFFERENT'}")
    print("The register is at version", newest(con))
    con.close()


if __name__ == "__main__":
    main()
