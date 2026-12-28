"""Change a thing under its old name, while somebody is fetching it in two parts."""

from visitor import Visitor

BEFORE = b"Musa   100\nKemi   200\n"
AFTER = b"Musa    50\nKemi   250\n"      # Musa has paid Kemi 50 naira. Together they still have 300.

if __name__ == "__main__":
    depot = Visitor("naija")
    depot.put("balances.txt", BEFORE)
    first = depot.get("balances.txt", "0-10")
    depot.put("balances.txt", AFTER)
    second = depot.get("balances.txt", "11-21")
    print((first + second).decode(), end="")
    print("together:", sum(int(line.split()[1]) for line in (first + second).splitlines()))
