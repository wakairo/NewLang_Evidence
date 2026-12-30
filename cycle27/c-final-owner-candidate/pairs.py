"""Measure ordinary CHECK, C17, native outcomes and refusal custody for the fixed pairs."""
import argparse
import csv
import hashlib
import re
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("compiler", type=Path)
parser.add_argument("adviser", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
rows = []


def execute(arguments):
    return subprocess.run(arguments, text=True, capture_output=True, timeout=45)


def diagnostic(run):
    match = re.search(r"error\([^)]*\)\[([^]]+)\]", run.stderr)
    return match[1] if match else "-"


for language in ("own", "heap"):
    fixtures = sorted((args.adviser / language).glob("*.nl"))
    assert len([p for p in fixtures if int(p.name.split("_", 1)[0]) < 18]) == 18
    for path in fixtures:
        index = int(path.name.split("_", 1)[0])
        prefix = args.output / f"{language}-{path.stem}"
        target = prefix.with_suffix(".c")
        sentinel = b"existing output must be preserved\n"
        target.write_bytes(sentinel)
        before = target.stat()
        checked = execute([args.compiler, "--check", path])
        emitted = execute([args.compiler, "--contracts=check", "--emit-c17-to", target, path])
        linked, ran = "-", "-"
        retained = "-"
        for phase, result in (("check", checked), ("emit", emitted)):
            prefix.with_suffix(f".{phase}.log").write_text(result.stdout + result.stderr)
        if emitted.returncode == 0:
            binary = prefix.with_suffix(".exe")
            link = execute(["gcc-14", "-std=c17", "-O2", "-pedantic-errors", "-fstack-clash-protection", target, "-o", binary])
            linked = link.returncode
            prefix.with_suffix(".link.log").write_text(link.stdout + link.stderr)
            if link.returncode == 0:
                run = execute([binary])
                ran = run.returncode
                prefix.with_suffix(".native.log").write_text(run.stdout + run.stderr)
        else:
            after = target.stat()
            preserved = target.read_bytes() == sentinel and (after.st_ino, after.st_mtime_ns) == (before.st_ino, before.st_mtime_ns)
            assert preserved, target
            retained = "yes"
        rows.append((language, index, path.name, hashlib.sha256(path.read_bytes()).hexdigest(),
                     checked.returncode, diagnostic(checked), emitted.returncode, diagnostic(emitted), linked, ran, retained))
with (args.output / "paired.tsv").open("w") as output:
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(["language", "index", "source", "sha256", "check", "check_code", "emit", "emit_code", "link", "native", "output_retained"])
    writer.writerows(rows)
for language in ("own", "heap"):
    relevant = [row for row in rows if row[0] == language and row[1] < 18]
    print(language, len(relevant), "CHECK", sum(row[4] == 0 for row in relevant),
          "C17/native", sum(row[6] == 0 and row[9] == 0 for row in relevant))
    print("  unresolved", [(row[1], row[5], row[7], row[9]) for row in relevant if row[9] != 0])
