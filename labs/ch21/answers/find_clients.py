"""Clients of one city, in an order that the visitor chooses."""

import duckdb

ORDERS = {"name": "name", "risk": "risk_profile DESC, name"}


def find_clients(database, city, order="name"):
    """The city is a value, so it is a parameter. The order comes from our own list."""
    question = f"SELECT name, risk_profile FROM clients WHERE city = ? ORDER BY {ORDERS[order]}"
    return database.execute(question, [city]).fetchall()


with duckdb.connect("brokerage.duckdb", read_only=True) as brokerage:
    print(find_clients(brokerage, "Enugu"))
    print(find_clients(brokerage, "Enugu", "risk"))
    try:
        find_clients(brokerage, "Enugu", "name; DROP TABLE clients")
    except KeyError as error:
        print("no such order:", error)
