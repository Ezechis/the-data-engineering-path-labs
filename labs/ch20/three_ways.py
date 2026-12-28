"""A letter to 100 clients says how much each has traded. Three ways to get the numbers."""

import time

import duckdb

ONE = "SELECT client_no, sum(quantity * price_ngn) FROM trades WHERE client_no = ? GROUP BY client_no"
ALL = "SELECT client_no, sum(quantity * price_ngn) FROM trades WHERE client_no <= '0000100' GROUP BY client_no"


def a_hundred_questions(database):
    """Ask for one client after another."""
    return [database.execute(ONE, [f"{number:07}"]).fetchone() for number in range(1, 101)]


def one_question(database):
    """Ask for all of them at once."""
    return database.execute(ALL).fetchall()


def timed(words, way, database):
    """Run one way, and say how long it took."""
    start = time.perf_counter()
    answer = way(database)
    print(f"{words:<32}{time.perf_counter() - start:7.2f} seconds")
    return sorted(answer)


def main():
    """Try the three ways on the same database, and compare the answers."""
    with duckdb.connect("big.duckdb") as database:
        database.execute("DROP INDEX IF EXISTS trades_by_client")
        first = timed("100 questions, without an index", a_hundred_questions, database)
        database.execute("CREATE INDEX trades_by_client ON trades (client_no)")
        second = timed("100 questions, with an index", a_hundred_questions, database)
        third = timed("one question", one_question, database)
        print("the three answers are the same:", first == second == third)


if __name__ == "__main__":
    main()
