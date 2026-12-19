from hashlib import sha256
from pathlib import Path
import sys

action, directory = sys.argv[1:]
root = Path(directory)
manifest = root / "MANIFEST.tsv"
members = set()
rows = []
for entry in sorted(root.rglob("*")):
    if entry == manifest:
        continue
    assert not entry.is_symlink(), entry
    if entry.is_dir():
        continue
    assert entry.is_file(), entry
    contents = entry.read_bytes()
    relative = entry.relative_to(root).as_posix()
    assert "\t" not in relative and "\n" not in relative, relative
    assert relative not in members, relative
    members.add(relative)
    rows.append((relative, len(contents), sha256(contents).hexdigest()))
table = "".join(f"{name}\t{size}\t{digest}\n" for name, size, digest in rows).encode()
if action == "create":
    assert not manifest.exists(), manifest
    manifest.write_bytes(table)
else:
    assert action == "check" and manifest.read_bytes() == table
print(len(rows), sum(size for _, size, _ in rows), sha256(table).hexdigest())
