"""Hold every company in a JSON file against the rules, and put aside those that break them.

    python3 documents.py agreements/company.schema.json data/companies.json

The good ones go into work/companies.jsonl, one on each line. The others go into aside/, with the reasons.
"""

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator


def faults(validator, document: dict) -> list[str]:
    """Return what is wrong with one document: where it is, and what was found there."""
    found = sorted(validator.iter_errors(document), key=lambda error: error.json_path)
    return [f"{'/'.join(map(str, error.absolute_path)) or 'at the top'}: {error.message}" for error in found]


def main(rules: str, file: str) -> int:
    """Sort the documents into good ones and others. Return the exit code."""
    validator = Draft202012Validator(json.loads(Path(rules).read_text(encoding="utf-8")))
    good = []
    for document in json.loads(Path(file).read_text(encoding="utf-8")):
        name, wrong = document.get("symbol", "without a symbol"), faults(validator, document)
        print(f"{name:<11} {'put aside' if wrong else 'as agreed'}")
        if not wrong:
            good.append(document)
            continue
        Path("aside").mkdir(exist_ok=True)
        Path(f"aside/{name}.json").write_text(json.dumps({"why": wrong, "document": document}, indent=2), encoding="utf-8")
        for sentence in wrong:
            print(f"  {sentence}")
    Path("work").mkdir(exist_ok=True)
    Path("work/companies.jsonl").write_text("".join(json.dumps(one) + "\n" for one in good), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
