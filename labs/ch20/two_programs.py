"""One program has big.duckdb open for writing. Can a second program use it too?"""

import subprocess

import duckdb

SECOND = ["duckdb", "-noheader", "-list", "big.duckdb", "-c", "SELECT count(*) FROM trades"]


def ask_from_a_second_program():
    """Start DuckDB's command as a program of its own, and return the first thing it says."""
    second = subprocess.run(SECOND, capture_output=True, text=True, encoding="utf-8")
    return (second.stdout + second.stderr).split(":")[0].strip()


with duckdb.connect("big.duckdb"):
    print("while the first program has the file:", ask_from_a_second_program())
print("when the first program has finished:  ", ask_from_a_second_program())
