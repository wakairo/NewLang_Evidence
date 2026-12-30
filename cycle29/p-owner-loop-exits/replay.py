#!/usr/bin/env python3
"""Check both source paths, output preservation, and generated-C exit behavior."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("compiler", type=Path)
parser.add_argument("trace", type=Path)
parser.add_argument("cc", type=Path)
parser.add_argument("--sanitize", action="store_true")
args = parser.parse_args()
here = Path(__file__).resolve().parent
codes = ("A1:1 F1 A2:1 F2 A3:1 F3", "N1:1", "A1:1 F1 N2:1",
         "A1:1 F1 A2:1 F2 N3:1")
sentinel = b"previous native artifact\n"
flags = ["-std=c17", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic"]
if args.sanitize:
    flags += ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]

print("input\toperation\tstate\tobservation")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    for source in sorted(here.glob("*.nl")):
        negative = source.stem.endswith("-leak")
        cfile = path / f"{source.stem}.c"
        cfile.write_bytes(sentinel)
        for mode, command in (("check", ["--check"]), ("emit", ["--emit-c17-to", cfile])):
            proc = subprocess.run([args.compiler.resolve(), *command, source],
                                  capture_output=True, text=True, timeout=30)
            first = re.search(r"error\([^)]+\)\[([^\]]+)\]", proc.stderr)
            code = first[1] if first else "-"
            expected = (3, "P5-SCOPE-OBLIGATION") if negative else (0, "-")
            assert (proc.returncode, code) == expected, (source, mode, proc.stderr)
            assert (cfile.read_bytes() == sentinel) == (negative or mode == "check")
            print(source.name, mode, "PASS", code, sep="\t")
        if negative:
            continue
        binary = path / source.stem
        subprocess.run([args.cc.resolve(), *flags, cfile, args.trace.resolve(),
                        "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", binary],
                       check=True, timeout=30)
        for trial, trace in enumerate(codes):
            proc = subprocess.run([binary], env={**os.environ, "P2507_FAIL": str(trial)},
                                  text=True, capture_output=True, timeout=30)
            assert proc.returncode == 0 and not proc.stderr
            assert proc.stdout.split() == trace.split()
            print(source.name, f"native-{trial}", "PASS", trace, sep="\t")
