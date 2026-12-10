import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

out = Path(__file__).resolve().parent
tests = Path.cwd() / "tests"
base, candidate = map(Path, sys.argv[1:])
sources = {}

def add(group, name, source):
    sources[f"{group}-{name}"] = source

scope = runpy.run_path(str(tests / "p2095/run.py"))
routine = scope["main"]
routine.__globals__.update(
    positive=lambda *args: None,
    negative=lambda compiler, path, check, diagnostic: add(
        "p2095", path.stem, path.read_bytes()
    ),
)
sys.argv = ["p2095", "ignored", "ignored", "ignored", "none"]
routine()
for group in ("p2103", "p2106"):
    scope = runpy.run_path(str(tests / group / "run.py"))
    for name, source, expected in scope["cases"]():
        if expected["after"]:
            add(group, name, source.encode())

for group, directory, filenames in (
    ("p728", "p728", [row["source"] for row in json.loads(
        (tests / "p728/negative-expectations.json").read_text())]),
    ("p701", "p701", [name + ".nl" for name in json.loads(
        (tests / "p701/negative-freeze.json").read_text())]),
    ("p817", "p813/sources", ["pump_true.nl", "pump_false.nl",
                             "charge_true.nl", "charge_false.nl"]),
    ("p508", "p508", ["field_roots.nl"]),
    ("p1592", "p1592/source", ["arithmetic-actual.nl"]),
):
    for filename in filenames:
        add(group, Path(filename).stem, (tests / directory / filename).read_bytes())

for name, source in sorted(sources.items()):
    raw = out / name
    raw.mkdir(exist_ok=True)
    path = raw / (name + ".nl")
    path.write_bytes(source)
    row = {"case": name, "source_sha256": hashlib.sha256(source).hexdigest()}
    for tag, compiler in (("base", base), ("current", candidate)):
        row[tag] = {}
        for mode, cmd in (("check", [compiler, "--check", path]),
                          ("c17", [compiler, path])):
            r = subprocess.run(cmd, capture_output=True, timeout=20)
            (raw / f"{tag}.{mode}.stdout").write_bytes(r.stdout)
            (raw / f"{tag}.{mode}.stderr").write_bytes(r.stderr)
            (raw / f"{tag}.{mode}.status").write_text(f"{r.returncode}\n")
            row[tag][mode] = r.returncode
        if row[tag]["c17"] == 0:
            c = (raw / f"{tag}.c17.stdout").read_bytes()
            (raw / "last.c").write_bytes(c)
            named = raw / "named.c"
            named.write_bytes(b"original sentinel")
            r = subprocess.run([compiler, "--emit-c17-to", named, path],
                               capture_output=True, timeout=20)
            row[tag]["named"] = r.returncode == 0 and not r.stdout and named.read_bytes() == c
            built = subprocess.run(
                ["gcc", "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                 "-O2", raw / "last.c", "-o", raw / "last.bin"], capture_output=True)
            (raw / f"{tag}.gcc.stderr").write_bytes(built.stderr)
            row[tag]["gcc"] = built.returncode
            if built.returncode == 0:
                r = subprocess.run([raw / "last.bin"], capture_output=True, timeout=5)
                row[tag]["native"] = r.returncode
    print(json.dumps(row), flush=True)
