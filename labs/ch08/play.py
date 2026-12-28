"""Type a file of lines at a Python prompt, and print what a person would see.

    python3 play.py prompts/names.txt

The chapter's prompt sessions are kept in prompts/ and played by this program, so
that what the book prints is what Python said. You do not need to understand it yet.
"""

import os
import subprocess
import sys

PROMPTS = (b">>> ", b"... ")


def read_until_prompt(stream: int) -> tuple[str, str]:
    """Return what was printed before the next prompt, and the prompt."""
    seen = b""
    while not seen.endswith(PROMPTS):
        piece = os.read(stream, 4096)
        if not piece:
            sys.exit("Python stopped before the session ended")
        seen += piece
    printed = seen[:-4].decode("utf-8").replace("\r\n", "\n")  # Windows ends lines its own way
    return printed, seen[-4:].decode("utf-8")


def play(path: str) -> None:
    """Type every line of a session file at a new Python prompt."""
    with open(path, encoding="utf-8") as file:
        lines = file.read().splitlines()
    settings = {**os.environ, "PYTHON_BASIC_REPL": "1", "PYTHONSTARTUP": "", "NO_COLOR": "1"}
    session = subprocess.Popen(
        [sys.executable, "-i", "-q", "-u"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=settings,
    )
    prompt = read_until_prompt(session.stdout.fileno())[1]
    for line in lines:
        print((prompt + line).rstrip())
        session.stdin.write(line.encode("utf-8") + b"\n")
        session.stdin.flush()
        printed, prompt = read_until_prompt(session.stdout.fileno())
        print(printed, end="")
    session.stdin.close()
    session.wait()


if __name__ == "__main__":
    play(sys.argv[1])
