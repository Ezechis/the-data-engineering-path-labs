"""Two tellers in PostgreSQL. Run it from labs/ch11:

    python3 ../ch20/two_tellers_postgres.py
"""

from windows import Window

READ = "SELECT balance_ngn FROM cash WHERE client_no = '0004127'"
WRITE = "UPDATE cash SET balance_ngn = {} WHERE client_no = '{}';"

first, second = Window(1), Window(2)

print("---- both read, and then both write ----")
for window in (first, second):
    window.say("BEGIN;")
    window.say(READ + ";")
first.say(WRITE.format("70000", "0004127"))
first.say("COMMIT;")
second.say(WRITE.format("50000", "0004127"))
second.say("COMMIT;")
first.say(READ + ";")

print("---- read, and keep the row ----")
first.say(WRITE.format("100000", "0004127"))
first.say("BEGIN;")
first.say(READ + " FOR UPDATE;")
second.say("BEGIN;")
answer = second.ask(READ + " FOR UPDATE;")
print("          (still no answer)" if second.is_waiting() else "          (it did not wait)")
first.say(WRITE.format("70000", "0004127"))
first.say("COMMIT;")
print("window 2, at last:")
answer()
second.say(WRITE.format("20000", "0004127"))
second.say("COMMIT;")

print("---- each holds what the other wants ----")
first.say("BEGIN;")
first.say(WRITE.format("balance_ngn - 1000", "0004127"))
second.say("BEGIN;")
second.say(WRITE.format("balance_ngn - 1000", "0083150"))
answer = first.ask(WRITE.format("balance_ngn + 1000", "0083150"))
print("          (still no answer)" if first.is_waiting() else "          (it did not wait)")
second.say(WRITE.format("balance_ngn + 1000", "0004127"))
second.say("ROLLBACK;")
answer()
first.say("COMMIT;")
first.close()
second.close()
