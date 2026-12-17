"""Keep completed tests' dedicated raw output with a byte-verified local pack."""
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tarfile

build = Path(sys.argv[1]).resolve()
assert build.parent == Path.cwd()
mode = build.name
inventory = json.loads(Path("raw/normal-full-inventory.json").read_bytes())["tests"]
origin = (Path.cwd() / "baseline-build").resolve()
complete = set()
for log in sys.argv[2:]:
    complete.update(re.findall(r'\bTest\s+#\d+:\s+(\S+)\s+\.+\s+Passed\b',
                               Path(log).read_text(errors="replace")))
consumers = {}
for test in inventory:
    for word in test.get("command", [])[1:]:
        path = Path(word.split("=", 1)[-1])
        if path.is_absolute() and origin in path.parents:
            name = path.relative_to(origin).parts[0]
            consumers.setdefault(name, set()).add(test["name"])

capsules = Path("capsules") / mode
capsules.mkdir(parents=True, exist_ok=True)
lock = (capsules / ".pack.lock").open("w")
fcntl.flock(lock, fcntl.LOCK_EX)
records = []
for name, owners in sorted(consumers.items()):
    d = build / name
    if (len(owners) != 1 or not owners.issubset(complete)
            or not d.is_dir() or d.is_symlink() or not name.startswith("p")):
        continue
    files = list(d.rglob("*"))
    if any(p.is_symlink() or (not p.is_dir() and not p.is_file()) for p in files):
        continue
    capsule = capsules / f"{name}.tar.gz"
    if capsule.exists():
        continue
    sizes = {p.relative_to(build).as_posix(): p.stat().st_size for p in files if p.is_file()}
    if len(files) < 40 and sum(sizes.values()) < 4 * 1024 * 1024:
        continue
    hashes = {}
    for relative in sizes:
        with (build / relative).open("rb") as stream:
            hashes[relative] = hashlib.file_digest(stream, "sha256").hexdigest()
    with tarfile.open(capsule, "x:gz", compresslevel=3) as output:
        output.add(d, arcname=name)
    with tarfile.open(capsule, "r:gz") as restored:
        members = [m for m in restored.getmembers() if m.isfile()]
        assert {m.name: m.size for m in members} == sizes
        for member in members:
            with restored.extractfile(member) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == hashes[member.name]
    assert {p.relative_to(build).as_posix() for p in d.rglob("*") if p.is_file()} == set(sizes)
    record = {"test": next(iter(owners)), "paths": len(files), "bytes": sum(sizes.values()),
              "archive": str(capsule), "members": hashes}
    with (capsules / "receipts.jsonl").open("a") as stream:
        stream.write(json.dumps(record) + "\n")
    shutil.rmtree(d)
    records.append((name, len(files)))
print(mode, "packed", records, "entries", sum(n for _, n in records))
