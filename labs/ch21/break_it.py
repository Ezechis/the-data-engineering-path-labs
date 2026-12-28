"""Three ways to get a parameter wrong."""

import duckdb

database = duckdb.connect("brokerage.duckdb", read_only=True)


def attempt(number, question, values):
    """Ask, and print the answer or the first line of the refusal."""
    print(f"{number}. {question}   with {values}")
    try:
        print("  ", database.execute(question, values).fetchall())
    except duckdb.Error as error:
        print("  ", type(error).__name__ + ":", str(error).splitlines()[0])


attempt(1, "SELECT name FROM clients WHERE city = ?", ["Lagos", "Kano"])
attempt(2, "SELECT count(*) FROM ?", ["clients"])
attempt(3, "SELECT name FROM clients WHERE city = '?'", [])
