"""Open the database, ask, and fetch the answer in three ways."""

import duckdb

QUESTION = "SELECT client_no, name, city FROM clients ORDER BY client_no"

with duckdb.connect("brokerage.duckdb", read_only=True) as database:
    answer = database.execute(QUESTION)
    print("columns:  ", [column[0] for column in answer.description])
    print("fetchone: ", answer.fetchone())
    print("fetchmany:", answer.fetchmany(2))
    print("fetchall: ", len(answer.fetchall()), "more")
    print("again:    ", answer.fetchone())
