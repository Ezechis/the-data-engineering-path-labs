"""Two people at work in the same PostgreSQL, so that you can see what each of them sees.

Lab files use it like this. Run them from labs/ch11, with the practice database started:

    first, second = Window(1), Window(2)
    first.say("BEGIN;")
    waiting = second.ask("UPDATE ...;")     # does not wait for the answer
    waiting()                               # now it does

Each Window is a psql of its own, exactly as if you had opened two terminals.
"""

import queue
import subprocess
import threading

PSQL = ["docker", "compose", "exec", "-T", "db", "psql", "-X", "-q", "-U", "postgres", "-d", "naija"]
END = "-- that was all --"


class Window:
    """One terminal with psql in it."""

    def __init__(self, number: int) -> None:
        self.number = number
        self.psql = subprocess.Popen(PSQL, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        self.lines: queue.Queue = queue.Queue()
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self) -> None:
        for line in self.psql.stdout:
            self.lines.put(line.rstrip())

    def ask(self, sql: str):
        """Send a statement. Return a function that waits for the answer and prints it."""
        print(f"window {self.number}> {sql}", flush=True)
        self.psql.stdin.write(f"{sql}\n\\echo {END}\n")
        self.psql.stdin.flush()

        def answer() -> None:
            while (line := self.lines.get(timeout=60)) != END:
                if line:
                    print(f"          {line}", flush=True)
        return answer

    def is_waiting(self, seconds: float = 2) -> bool:
        """Say whether this window has had no answer at all for so many seconds."""
        try:
            line = self.lines.get(timeout=seconds)
        except queue.Empty:
            return True
        self.lines.put(line)
        return False

    def say(self, sql: str) -> None:
        """Send a statement, wait for the answer, and print it."""
        self.ask(sql)()

    def close(self) -> None:
        """Leave psql."""
        self.psql.stdin.close()
        self.psql.wait(timeout=60)
