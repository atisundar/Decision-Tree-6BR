"""Reconstruct verified frozen archive; no network needed."""
import hashlib,json,pathlib
p=pathlib.Path(__file__).resolve().parent
m=json.loads((p/"manifest.json").read_text())
h=hashlib.sha256()
out=p/m["name"]
with out.open("wb") as f:
 for part in m["parts"]:
  b=(p/part["file"]).read_bytes()
  assert len(b)==part["bytes"] and hashlib.sha256(b).hexdigest()==part["sha256"]
  f.write(b);h.update(b)
assert h.hexdigest()==m["sha256"] and out.stat().st_size==m["bytes"]
print("Verified:",out.name)
