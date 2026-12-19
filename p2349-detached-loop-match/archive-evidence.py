import hashlib
import json
from pathlib import Path
import re
import sys

raw = Path(__file__).resolve().parent
review = raw.parents[1] / "option-a-current"
allowed = {".nl", ".c", ".stdout", ".stderr", ".txt", ".json", ".jsonl", ".log",
           ".xml", ".diff", ".py", ".md", ".sha256"}
secret = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[a-zA-Z0-9_]{40,}|[?&](?:sig|token)=[^\s]+')
excluded = {"ctest-inventory.json", "archive-workdir.txt"}

def files(folder):
    return (p for p in sorted(folder.rglob("*")) if p.is_file())

def manifest(folder):
    return {
        p.relative_to(folder).as_posix(): {
            "bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()
        }
        for p in files(folder) if p.name != "MANIFEST.json"
    }

def add(p, destination):
    if p.suffix not in allowed or p.name in excluded:
        return
    content = p.read_bytes()
    if p.is_symlink() or secret.search(content) or b"\0" in content:
        raise ValueError(p)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)

def stage(destination):
    destination.mkdir()
    for p in files(raw):
        add(p, destination / p.relative_to(raw))
    for p in files(review):
        add(p, destination / "option-a" / p.relative_to(review))
    data = json.dumps(manifest(destination), indent=2) + "\n"
    (destination / "MANIFEST.json").write_text(data)

def verify(restore, original):
    data = (restore / "MANIFEST.json").read_bytes()
    assert data == original.read_bytes()
    rows = json.loads(data)
    assert rows == manifest(restore)
    assert not any(p.is_symlink() for p in restore.rglob("*"))
    print(f'{len(rows)} files, {sum(row["bytes"] for row in rows.values())} bytes, '
          f'MANIFEST SHA-256 {hashlib.sha256(data).hexdigest()}')

if sys.argv[1] == "stage":
    stage(Path(sys.argv[2]))
else:
    verify(Path(sys.argv[2]), Path(sys.argv[3]))
