"""One person, twice: find the pairs among a hundred thousand clients.

    python people.py few       five clients whom you know, each beside each
    python people.py many      a hundred thousand clients, all of them invented

For each pair there are points: 4 for the same telephone, 3 for the same birthday, up to 3 for the name.
From 7 points on it is one person. From 5 on, a person has to look. The rest are strangers.
"""

import random
import sys
import time
from datetime import date, timedelta

import duckdb

SAME, ASK = 7, 5
FEW = [
    ("0013350", "Kola Bello", "08030001111", date(1961, 5, 2)), ("0052216", "Kola Bello", "08170002222", date(1988, 9, 14)),
    ("0031544", "Halima Yusuf", "08050003333", date(1979, 3, 21)), ("0070012", "YUSUF, Halima", "+234 805 000 3333", date(1979, 3, 21)),
    ("0070388", "Halimat Yusuf", "08060004444", date(1979, 3, 12)),
]
FIRST = ("Adaeze, Aisha, Amaka, Bala, Bisi, Chidi, Chioma, Danladi, Ebuka, Efe, Emeka, Fatima, Funke, Grace, "
         "Halima, Ibrahim, Ifeoma, Ismaila, Kelechi, Kola, Musa, Ngozi, Nkechi, Obinna, Ogechi, Olu, Sade, "
         "Samuel, Tunde, Uche, Umar, Yemi, Zainab").split(", ")
LAST = ("Abubakar, Adebayo, Adeyemi, Afolabi, Akpan, Aliyu, Bello, Danjuma, Eze, Garba, Ibe, Idris, Igwe, "
        "Lawal, Mohammed, Musa, Nnamdi, Nwosu, Obi, Ogunleye, Okafor, Okeke, Okonkwo, Oladipo, Onuoha, Sani, "
        "Suleiman, Udo, Umeh, Usman, Yusuf").split(", ")
# The same person writes a name and a telephone number in more ways than one. First, one way for all.
TIDY = """
CREATE OR REPLACE TABLE tidy AS
SELECT number, name, born, right(regexp_replace(phone, '[^0-9]', '', 'g'), 10) AS phone,
       array_to_string(list_sort(string_split(trim(regexp_replace(lower(name), '[^a-z]+', ' ', 'g')), ' ')), ' ') AS words
FROM clients
"""
PAIRS = f"""
CREATE OR REPLACE TABLE pairs AS
WITH worth AS (%s),
near AS (
    SELECT a.number AS one, b.number AS other, a.name, b.name AS other_name,
           a.phone = b.phone AS same_phone, a.born = b.born AS same_day, jaro_winkler_similarity(a.words, b.words) AS alike
    FROM worth AS w
    JOIN tidy AS a ON a.number = w.one
    JOIN tidy AS b ON b.number = w.other
)
SELECT *, 4 * CAST(same_phone AS INTEGER) + 3 * CAST(same_day AS INTEGER)
          + CASE WHEN alike >= 0.97 THEN 3 WHEN alike >= 0.90 THEN 2 ELSE 0 END AS points,
       CASE WHEN points >= {SAME} THEN 'one person' WHEN points >= {ASK} THEN 'somebody looks' ELSE 'strangers' END AS verdict
FROM near
"""
EVERYBODY = "SELECT a.number AS one, b.number AS other FROM tidy AS a JOIN tidy AS b ON a.number < b.number"
# Whoever shares neither a telephone nor a birthday is not even compared
WORTH_A_LOOK = f"{EVERYBODY} AND a.phone = b.phone UNION {EVERYBODY} AND a.born = b.born"


def slip(dice: random.Random, name: str, phone: str, born: date) -> tuple[str, str, date]:
    """Write down the same person once more, as somebody else would have done it."""
    first, last = name.split()
    name = dice.choice([name, f"{last.upper()}, {first}", f"{first[:-1]} {last}", f"{first} {last}h"])
    phone = dice.choice([phone, "+234 " + phone[1:], f"080{dice.randrange(10**8):08}"])
    return name, phone, dice.choice([born, born, born, born + timedelta(days=9)])


def invent(many: int, twice: int) -> tuple[list[tuple], set[tuple[str, str]]]:
    """Return so many clients, and which of them are really one person."""
    dice = random.Random(33)
    clients, truth = [], set()
    for number in range(many - twice):
        name = f"{dice.choice(FIRST)} {dice.choice(LAST)}"
        phone = f"0{dice.choice(['803', '805', '706', '813', '816', '903'])}{dice.randrange(10**7):07}"
        clients.append((f"{number:07}", name, phone, date(1945, 1, 1) + timedelta(days=dice.randrange(22_000))))
    for number, old in enumerate(dice.sample(clients, twice), start=many - twice):
        clients.append((f"{number:07}", *slip(dice, *old[1:])))
        truth.add((old[0], f"{number:07}"))
    return clients, truth


def load(database: duckdb.DuckDBPyConnection, clients: list[tuple]) -> None:
    """Put the clients into a table, and write their names and telephones in one way."""
    database.execute("CREATE TABLE clients (number VARCHAR, name VARCHAR, phone VARCHAR, born DATE)")
    for start in range(0, len(clients), 5000):
        some = clients[start:start + 5000]
        database.execute("INSERT INTO clients SELECT unnest(?), unnest(?), unnest(?), unnest(?)", [list(column) for column in zip(*some)])
    database.execute(TIDY)


def few() -> None:
    """Compare everybody with everybody."""
    with duckdb.connect() as database:
        load(database, FEW)
        database.execute(PAIRS % EVERYBODY)
        database.sql("SELECT one, other, name, other_name, points, verdict FROM pairs ORDER BY points DESC, one, other").show()


def many() -> None:
    """Find the pairs among a hundred thousand, and compare them with what is true."""
    clients, truth = invent(100_000, 600)
    with duckdb.connect() as database:
        load(database, clients)
        began = time.perf_counter()
        database.execute(PAIRS % WORTH_A_LOOK)
        seconds = time.perf_counter() - began
        found = {(one, other): verdict for one, other, verdict in database.execute("SELECT one, other, verdict FROM pairs").fetchall()}
    print(f"{len(clients) * (len(clients) - 1) // 2:>13,} pairs of clients")
    print(f"{len(found):>13,} that share a telephone or a birthday")
    for verdict in ("one person", "somebody looks", "strangers"):
        said = {pair for pair, what in found.items() if what == verdict}
        print(f"{len(said):>13,} {verdict}: {len(said & truth)} of them are really one person")
    print(f"{len(truth - found.keys()):>13,} were one person, and were never compared")
    print(f"The comparing took {seconds:.1f} seconds", file=sys.stderr)


if __name__ == "__main__":
    {"few": few, "many": many}.get(sys.argv[-1], lambda: sys.exit(__doc__))()
