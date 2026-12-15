"""Stage completed P2282 observations without copying build executables."""
from pathlib import Path
import os
import sys

source, target = map(Path, sys.argv[1:3])
target.mkdir()
extensions = {
    ".log", ".json", ".txt", ".sha256", ".diff", ".stdout", ".stderr",
    ".status", ".command", ".pank", ".c", ".sh", ".py", ".yaml",
}
root_metadata = {"adopted-pin", "private-pin", "final-pin"}
files = []
for path in sorted(source.rglob("*")):
    if not path.is_file() or path.is_symlink():
        continue
    relative = path.relative_to(source)
    # The run-specific selection is retained alongside the raw result. Two
    # historical P1208 work directories also retain executable files locally.
    if path.name == "inventory.json" or "p1208-output" in relative.parts:
        continue
    if path.suffix in extensions or path.name in root_metadata:
        files.append((path, target / relative))
for path, destination in files:
    destination.parent.mkdir(parents=True, exist_ok=True)
    os.link(path, destination)
print(f"Staged {len(files)} evidence members.")
