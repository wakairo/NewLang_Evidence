#!/usr/bin/env python3
"""Record ordinary CHECK and named C17 verdicts for fixed NewLang evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("compiler", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--advisor", action="store_true", help="also check the two published 18-case cohorts")
args = parser.parse_args()
compiler = args.compiler.resolve(strict=True)
output = args.output.resolve()
output.mkdir(parents=True, exist_ok=True)
base = Path(__file__).resolve().parent

paths = sorted([*base.glob("cases/*.pank"), *base.glob("legacy/*")])
if args.advisor:
    paths.extend(sorted(base.glob("advisor/*/*.nl")))
paths.append(base / "advisor" / "check-accepts-c17-refuses.nl")
records = {}
sentinel = b"existing named output\n"


def run(arguments):
    result = subprocess.run([str(compiler), *map(str, arguments)], cwd=base,
                            capture_output=True, encoding="utf-8", timeout=40)
    first = re.search(r'error\([^)]+\)\[([^]]+)\]', result.stderr)
    return {"exit": result.returncode, "code": first[1] if first else "-",
            "stdout": result.stdout, "stderr": result.stderr}


for source in paths:
    path = source.relative_to(base)
    item = {"source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "check": run(["--check", path])}
    if path.parts[0] != "advisor" or len(path.parts) == 2:
        c17 = output / path.with_suffix(".c")
        c17.parent.mkdir(parents=True, exist_ok=True)
        c17.write_bytes(sentinel)
        item["c17"] = run(["--emit-c17-to", c17, path])
        current = c17.read_bytes()
        if item["c17"]["exit"] == 0:
            assert current != sentinel
            item["c17"]["sha256"] = hashlib.sha256(current).hexdigest()
        else:
            assert current == sentinel
            item["c17"]["retained"] = True
    records[path.as_posix()] = item
    if "c17" in item:
        print(path, item["check"]["exit"], item["check"]["code"],
              item["c17"]["exit"], item["c17"]["code"])

manifest = {"compiler_sha256": hashlib.sha256(compiler.read_bytes()).hexdigest(), "inputs": records}
(output / "checks.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
