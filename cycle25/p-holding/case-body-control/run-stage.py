"""Measure the pinned §18.1c positive inputs at one compiler checkpoint."""

import argparse
from pathlib import Path
import re
import subprocess


def run(binary, arguments, results, stem):
    process = subprocess.run([binary, *arguments], capture_output=True, timeout=90)
    (results / (stem + ".stdout")).write_bytes(process.stdout)
    (results / (stem + ".stderr")).write_bytes(process.stderr)
    codes = re.findall(rb"\[([A-Z0-9-]+)\]", process.stderr)
    return process.returncode, codes[0].decode() if codes else "-"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("sources", type=Path, nargs="+")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    print("input\tcheck\tfirst_check_diagnostic\tc17\tfirst_c17_diagnostic")
    for source in args.sources:
        code, reason = run(args.compiler, ["--check", source], args.out,
                           source.stem + ".check")
        path = args.out / (source.stem + ".c")
        path.write_text("prior named output\n")
        if code not in (0, 3, 4):
            print(source.name, code, reason, "-", "-", sep="\t", flush=True)
            continue
        emitted, emission_reason = run(args.compiler, ["--emit-c17-to", path, source],
                                       args.out, source.stem + ".c17")
        if emitted:
            assert path.read_text() == "prior named output\n", (source, emitted)
        print(source.name, code, reason, emitted, emission_reason, sep="\t", flush=True)


if __name__ == "__main__":
    main()
