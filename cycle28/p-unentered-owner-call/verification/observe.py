"""Record ordinary CHECK and named C17 for a selected set of source programs."""

import argparse
from pathlib import Path
import re
import subprocess


SENTINEL = b"prior named output\n"


def run(compiler, arguments, output, key):
    result = subprocess.run([compiler, *arguments], capture_output=True, timeout=90)
    (output / f"{key}.stdout").write_bytes(result.stdout)
    (output / f"{key}.stderr").write_bytes(result.stderr)
    diagnostic = re.search(rb"error\([^\n]*?\)\[([A-Z0-9-]+)\]", result.stderr)
    return result.returncode, diagnostic[1].decode() if diagnostic else "-"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refusals", action="store_true")
    parser.add_argument("compiler", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("sources", type=Path, nargs="+")
    args = parser.parse_args()
    args.output.mkdir()
    print("input\tcheck\tcheck_diagnostic\tc17\tc17_diagnostic\tprior_output", flush=True)
    for source in args.sources:
        name = source.stem
        result, check = run(args.compiler, ["--check", source], args.output, name + ".check")
        if args.refusals and result != 3:
            print(source.name, result, check, "-", "-", "-", sep="\t", flush=True)
            raise SystemExit(f"{source}: expected CHECK exit 3")
        if result not in (0, 3):
            print(source.name, result, check, "-", "-", "-", sep="\t", flush=True)
            continue
        generated = args.output / f"{name}.c"
        generated.write_bytes(SENTINEL)
        emitted, c17 = run(args.compiler, ["--emit-c17-to", generated, source],
                           args.output, name + ".c17")
        preserved = generated.read_bytes() == SENTINEL
        print(source.name, result, check, emitted, c17,
              "retained" if preserved else "written", sep="\t", flush=True)
        if emitted and not preserved:
            raise SystemExit(f"{source}: compiler clobbered its named output")
        if args.refusals and (emitted != 3 or c17 != check):
            raise SystemExit(f"{source}: named C17 did not reproduce CHECK refusal")


if __name__ == "__main__":
    main()
