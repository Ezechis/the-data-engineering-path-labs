"""Somebody types a name into a search box. Two ways to look for it, and four names."""

import duckdb

NAMES = [
    "Halima Yusuf",
    "Sade O'Brien",
    "x' OR 'a' = 'a",
    "x'; DROP TABLE newsletter; --",
]


def new_newsletter():
    """Return a database with a table that we can afford to lose."""
    database = duckdb.connect()
    database.execute("CREATE TABLE newsletter (name VARCHAR, email VARCHAR)")
    database.execute("""INSERT INTO newsletter VALUES ('Halima Yusuf', 'halima.yusuf@example.com'),
        ('Sade O''Brien', 'sade@example.org'), ('Ifeoma Udo', 'ifeoma.udo@example.com')""")
    return database


def glued(database, name):
    """Put the name into the text of the question. Never do this."""
    return database.execute(f"SELECT email FROM newsletter WHERE name = '{name}'").fetchall()


def with_a_parameter(database, name):
    """Send the question and the name apart from each other."""
    return database.execute("SELECT email FROM newsletter WHERE name = ?", [name]).fetchall()


def main():
    """Try both ways with each name, each time on a new table."""
    for way in (glued, with_a_parameter):
        print(f"---- {way.__name__} ----")
        for name in NAMES:
            database = new_newsletter()
            try:
                answer = [email for (email,) in way(database, name)]
            except duckdb.Error as error:
                answer = type(error).__name__
            print(f"{name}\n    {answer}")
            if not database.execute("SHOW TABLES").fetchall():
                print("    AND THE TABLE IS GONE")


if __name__ == "__main__":
    main()
