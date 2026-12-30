"""Wednesday night. Tunde helps himself on the landlord's page, for the computer had gone off while it waited for a late list."""

import json
from pathlib import Path

file = Path("rented.json")
have = json.loads(file.read_text(encoding="utf-8"))
have["computer.evening"]["off_after_minutes"] = 240
have["depot.for-tunde"] = {"region": "af-south-1", "gigabytes": 3, "public": False, "tags": {}}
file.write_text(json.dumps(have, indent=2) + "\n", encoding="utf-8")
print("Two clicks, and the evening went through.")
