from pathlib import Path
import hashlib
import json
base = Path(__file__).resolve().parent
m = json.loads((base / "manifest.json").read_text())
def sha(b): return hashlib.sha256(b).hexdigest()
chunks = []
for part in m["parts"]:
    b = (base / part["file"]).read_bytes()
    if len(b) != part["bytes"] or sha(b) != part["sha256"]:
        raise SystemExit("Part failed verification: " + part["file"])
    chunks.append(b)
all_bytes = b"".join(chunks)
if len(all_bytes) != m["bytes"] or sha(all_bytes) != m["sha256"]:
    raise SystemExit("Archive verification failed")
dest = base / m["name"]
if dest.exists() and dest.read_bytes() != all_bytes:
    raise SystemExit("Destination exists with different content")
dest.write_bytes(all_bytes)
print("Verified:", dest, sha(all_bytes))
