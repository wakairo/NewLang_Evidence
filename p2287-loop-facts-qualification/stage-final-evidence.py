"""Stage P2287 evidence, keeping the separately verified FIRST untouched."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

base, cohort = map(Path, sys.argv[1:])
cohort.mkdir()
extensions = {".log", ".json", ".txt", ".md", ".sha256", ".diff", ".pank", ".nl",
              ".c", ".h", ".py", ".stdout", ".stderr", ".out", ".err",
              ".command", ".status", ".yaml"}
metadata = {"pin", "frozen-utc", "started-utc", "finished-utc", "first-archive-pin"}
retained = []
for path in sorted(base.rglob("*")):
    if not path.is_file() or path.is_symlink():
        continue
    relative = path.relative_to(base)
    if relative.parts[0] == "first" or path.name == "inventory-before-build.json":
        continue
    if path.suffix not in extensions and path.name not in metadata:
        continue
    if path.stat().st_size > 95000000:
        with path.open("rb") as stream:
            from hashlib import file_digest
            digest = file_digest(stream, "sha256").hexdigest()
        retained.append(dict(path=str(relative), bytes=path.stat().st_size, sha256=digest))
        continue
    target = cohort / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    os.link(path, target)
(cohort / "retained-large-local.json").write_text(json.dumps(retained, indent=2) + "\n")
