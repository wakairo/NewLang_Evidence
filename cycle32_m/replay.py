#!/usr/bin/env python3
"""Replay compiler entry points for the fixed public compiler-conformance cases."""

import argparse
import csv
import hashlib
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

DIAGNOSIS = re.compile(r"error\([^)]+\)\[([^]]+)\]")


def run(command):
    started = subprocess.run(command, text=True, capture_output=True, timeout=15)
    diagnostic = DIAGNOSIS.search(started.stderr)
    return started.returncode, diagnostic[1] if diagnostic else "-"


def sequence(prelude, count):
    lines = ["fn main() -> unit {"]
    for i in range(count):
        lines.extend((
            f"    let a{i} = open_letter(u8(5));",
            f"    let b{i} = open_letter(u8(6));",
            f"    let k{i} = if (true) {{ let r = close_letter(b{i}); a{i} }} "
            f"else {{ let r = close_letter(a{i}); b{i} }};",
            f"    let z{i} = close_letter(k{i});",
        ))
    lines.append("}")
    return prelude + "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("originals", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    sources = args.output / "sequential"
    sources.mkdir(exist_ok=True)
    for kind in ("own", "heap"):
        seed = args.originals / f"loop-and-mixed-origin/{kind}/e1_mixed_tail.nl"
        prelude = seed.read_text().partition("fn g(")[0]
        assert prelude and "fn open_letter" in prelude
        for count in (4, 5):
            (sources / f"{kind}-{count}.nl").write_text(sequence(prelude, count))

    public_cases = (
        "runtime-condition", "runtime-condition-2",
        "one-condition-six-spellings", "choice-called-from-loop",
        "loop-and-mixed-origin",
    )
    public = sorted(
        source for folder in public_cases
        for source in (args.originals / folder).rglob("*.nl")
    )
    cases = [(source.relative_to(args.originals), source) for source in public]
    cases += [(source.relative_to(args.output), source) for source in sorted(sources.glob("*.nl"))]
    with (args.output / "entries.tsv").open("w") as output, TemporaryDirectory() as temporary:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(("source", "sha256", "check", "check_code", "entry", "emit", "emit_code"))
        for i, (name, source) in enumerate(cases):
            check, check_code = run([args.compiler, "--check", source])
            text = source.read_bytes()
            entry = "--emit-c-library" if b"export(c)" in text else "--emit-c17-to"
            destination = Path(temporary) / (f"m32-{i}" if entry == "--emit-c-library" else f"m32-{i}.c")
            emit, emit_code = run([args.compiler, entry, destination, source])
            writer.writerow((name, hashlib.sha256(text).hexdigest(), check, check_code, entry, emit, emit_code))


if __name__ == "__main__":
    main()
