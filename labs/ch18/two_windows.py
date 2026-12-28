"""What does the second person see while the first is still at it? Run it from labs/ch11:

    python3 ../ch18/two_windows.py
"""

from windows import Window

CASH = "SELECT balance_ngn FROM cash WHERE client_no = '0004127';"

first, second = Window(1), Window(2)
first.say("CREATE TABLE cash (client_no VARCHAR PRIMARY KEY, balance_ngn NUMERIC(14,2) NOT NULL CHECK (balance_ngn >= 0));")
first.say("INSERT INTO cash VALUES ('0004127', 150000);")
first.say("BEGIN;")
first.say("UPDATE cash SET balance_ngn = balance_ngn + 49000 WHERE client_no = '0004127';")
first.say(CASH)
second.say(CASH)
first.say("COMMIT;")
second.say(CASH)
first.close()
second.close()
