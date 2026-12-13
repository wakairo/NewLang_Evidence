#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
head=$(cut -d' ' -f1 rework/qualified/identity.txt)
test "$(git -C source rev-parse HEAD)" = "$head"
test -z "$(git -C source status --porcelain)"
python3 - <<'PY' >rework/qualified/pre-run-cleanup.txt
from pathlib import Path
import json
import shutil
assets = Path("rework/prototype-d7f7f7aa/qualified")
path = Path("build").resolve()
inventory = json.loads((assets / "normal-inventory.json").read_bytes())
commands = {n["name"]: n["command"] for n in inventory["tests"]}
for row in (assets / "pre-run-cleanup.txt").read_text().splitlines():
    name, basename, size = row.split()
    folder = path / basename
    assert folder.parent == path and str(folder) in commands[name] and basename.startswith(name.split("_")[0] + "-")
    if folder.exists():
        assert folder.is_dir() and not folder.is_symlink()
        count = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
        shutil.rmtree(folder)
        print(name, basename, count)
PY
printf '%s\n' "$head" >rework/qualified/normal-head.txt
cmake --build build --parallel 3 >rework/qualified/normal-build.log 2>&1
ctest --test-dir build --show-only=json-v1 >rework/qualified/normal-inventory.json
sha256sum build/newlangc >rework/qualified/compiler.sha256
suite=0
ctest --test-dir build --parallel 4 --output-on-failure --output-junit "$PWD/rework/qualified/normal.xml" >rework/qualified/normal.log 2>&1 || suite=$?
printf '%s\n' "$suite" >rework/qualified/normal-ctest.status
test "$(git -C source rev-parse HEAD)" = "$head"
tail -n 5 rework/qualified/normal.log
