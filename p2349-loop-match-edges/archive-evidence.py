import hashlib
import json
from pathlib import Path
import re
import sys

raw = Path(__file__).resolve().parent
allowed = {".nl", ".c", ".stdout", ".stderr", ".txt", ".json", ".jsonl",
           ".log", ".xml", ".diff", ".py", ".md", ".sha256"}
secret = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[a-zA-Z0-9_]{40,}|[?&](?:sig|token)=[^\s]+')
excluded = {"archive-workdir.txt", "publication-ctest-inventory.json"}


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


def stage(destination):
    destination.mkdir()
    for source in files(raw):
        rel = source.relative_to(raw)
        if (source.suffix not in allowed or source.name in excluded or
                rel.parts[0].startswith(("prior-p1217-", "pre-final-p1217-"))):
            continue
        data = source.read_bytes()
        if source.is_symlink() or secret.search(data) or b"\0" in data:
            raise ValueError(rel)
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (destination / "MANIFEST.json").write_text(json.dumps(manifest(destination), indent=2) + "\n")


def verify(restore, original):
    data = (restore / "MANIFEST.json").read_bytes()
    assert data == original.read_bytes()
    rows = json.loads(data)
    assert rows == manifest(restore)
    assert not any(p.is_symlink() for p in restore.rglob("*"))
    print(f'{len(rows)} files, {sum(r["bytes"] for r in rows.values())} bytes, '
          f'MANIFEST SHA-256 {hashlib.sha256(data).hexdigest()}')


if sys.argv[1] == "stage":
    stage(Path(sys.argv[2]))
else:
    verify(Path(sys.argv[2]), Path(sys.argv[3]))
