"""Look for a file in every layer of an image.

    docker save IMAGE | python3 look_inside.py secret.txt
"""

import io
import json
import sys
import tarfile

wanted = sys.argv[1]
parts: dict[str, bytes] = {}
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|*") as image:
    for part in image:
        if part.isfile():
            parts[part.name] = image.extractfile(part).read()

layers = json.loads(parts["manifest.json"])[0]["Layers"]
for number, name in enumerate(layers, start=1):
    with tarfile.open(fileobj=io.BytesIO(parts[name])) as layer:
        for file in layer:
            if file.name == wanted:
                print(f"layer {number} of {len(layers)}: {layer.extractfile(file).read().decode().strip()}")
            elif file.name == f".wh.{wanted}":
                print(f"layer {number} of {len(layers)}: a mark that hides {wanted}")
