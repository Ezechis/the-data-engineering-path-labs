"""Two tellers pay money out of one account at the same moment. There are 100,000 naira in it.

Teller 1 pays 30,000 and teller 2 pays 50,000. So 20,000 must be left.
Each function is one way to do it, and gives back what is left.
"""

import duckdb


def new_bank():
    """Return a database with one account, and two tellers who are connected to it."""
    bank = duckdb.connect()
    bank.execute("CREATE TABLE cash (client_no VARCHAR PRIMARY KEY, balance_ngn INTEGER NOT NULL CHECK (balance_ngn >= 0))")
    bank.execute("INSERT INTO cash VALUES ('0004127', 100000)")
    return bank.cursor(), bank.cursor()


def balance(teller):
    """Read what is in the account."""
    return teller.execute("SELECT balance_ngn FROM cash WHERE client_no = '0004127'").fetchone()[0]


def write(teller, amount):
    """Write a new balance."""
    teller.execute("UPDATE cash SET balance_ngn = ? WHERE client_no = '0004127'", [amount])


def read_then_write():
    """Both read, both do the sum in their heads, and both write."""
    one, two = new_bank()
    seen_by_one = balance(one)
    seen_by_two = balance(two)
    write(one, seen_by_one - 30000)
    write(two, seen_by_two - 50000)
    return balance(one)


def database_does_the_sum():
    """Nobody reads. Each tells the database how much to take away."""
    one, two = new_bank()
    pay = "UPDATE cash SET balance_ngn = balance_ngn - ? WHERE client_no = '0004127'"
    one.execute(pay, [30000])
    two.execute(pay, [50000])
    return balance(one)


def in_transactions():
    """Both read and write inside a transaction. The second is refused, and begins again."""
    one, two = new_bank()
    one.execute("BEGIN")
    two.execute("BEGIN")
    seen_by_one = balance(one)
    seen_by_two = balance(two)
    write(one, seen_by_one - 30000)
    one.execute("COMMIT")
    try:
        write(two, seen_by_two - 50000)
    except duckdb.TransactionException as refusal:
        print("   teller 2 is refused:", str(refusal).split(": ")[-1])
        two.execute("ROLLBACK")
        two.execute("BEGIN")
        write(two, balance(two) - 50000)
    two.execute("COMMIT")
    return balance(one)


def only_if_unchanged():
    """Each writes only if the balance is still the one that was read."""
    one, two = new_bank()
    careful = "UPDATE cash SET balance_ngn = ? WHERE client_no = '0004127' AND balance_ngn = ? RETURNING balance_ngn"
    seen_by_one = balance(one)
    seen_by_two = balance(two)
    one.execute(careful, [seen_by_one - 30000, seen_by_one]).fetchall()
    while not two.execute(careful, [seen_by_two - 50000, seen_by_two]).fetchall():
        print("   teller 2 changed no row, and reads again")
        seen_by_two = balance(two)
    return balance(one)


def main():
    """Try the four ways."""
    for number, way in enumerate([read_then_write, database_does_the_sum, in_transactions, only_if_unchanged], start=1):
        print(f"{number}. {way.__name__}")
        print(f"   left in the account: {way():,}")


if __name__ == "__main__":
    main()
