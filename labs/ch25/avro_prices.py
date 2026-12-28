"""The second reading: write prices as Avro, then read them with a newer agreement."""

import io
import json
from decimal import Decimal

import fastavro
from fastavro.read import SchemaResolutionError

PRICE = {"type": "bytes", "logicalType": "decimal", "precision": 12, "scale": 2}
OLD = {"type": "record", "name": "Price", "fields": [
    {"name": "symbol", "type": "string"},
    {"name": "close", "type": PRICE},
]}
BOARD = {"name": "board", "type": ["null", "string"]}
WITH_A_DEFAULT = OLD | {"fields": [*OLD["fields"], BOARD | {"default": None}]}
WITHOUT_ONE = OLD | {"fields": [*OLD["fields"], BOARD]}

rows = [{"symbol": f"SHARE{number:03d}", "close": Decimal(number * 100 + 45) / 100} for number in range(1, 1001)]
file = io.BytesIO()
fastavro.writer(file, fastavro.parse_schema(OLD), rows)
as_json = "\n".join(json.dumps({"symbol": row["symbol"], "close": str(row["close"])}) for row in rows)
print(f"1,000 prices: {len(as_json):,} bytes as JSON, and {len(file.getvalue()):,} as Avro")

for words, newer in (("a new field with a default", WITH_A_DEFAULT), ("a new field without one", WITHOUT_ONE)):
    file.seek(0)
    try:
        first = next(fastavro.reader(file, fastavro.parse_schema(newer)))
        print(f"{words}: {first['symbol']} {first['close']} {first['board']}")
    except SchemaResolutionError as error:
        print(f"{words}: REFUSED, {error}")
