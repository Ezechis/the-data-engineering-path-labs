"""The same steps with PostgreSQL. It needs the practice database of Lab 11, and psycopg."""

import os

import psycopg

WHERE = {"host": "localhost", "dbname": "naija", "user": "postgres", "password": os.environ["POSTGRES_PASSWORD"]}
PEOPLE = [("Halima Yusuf", "halima.yusuf@example.com"), ("Sade O'Brien", "sade@example.org")]


def how_many():
    """Open a new connection, and count the rows."""
    with psycopg.connect(**WHERE) as database:
        return database.execute("SELECT count(*) FROM newsletter").fetchone()[0]


with psycopg.connect(**WHERE) as database:
    database.execute("CREATE TABLE newsletter (name VARCHAR, email VARCHAR)")
    for person in PEOPLE:
        database.execute("INSERT INTO newsletter VALUES (%s, %s)", person)
    found = database.execute("SELECT email FROM newsletter WHERE name = %s", ["Sade O'Brien"])
    print(found.fetchall())
print("after the block:", how_many())

database = psycopg.connect(**WHERE)
database.execute("DELETE FROM newsletter")
database.close()
print("deleted, and closed without a commit:", how_many())

database = psycopg.connect(**WHERE)
database.execute("DELETE FROM newsletter")
database.commit()
database.close()
print("deleted, with a commit:", how_many())
