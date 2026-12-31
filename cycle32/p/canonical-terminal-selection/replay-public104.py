"""Compare the previous cycle's pinned public matrix at the usual entrances."""
import argparse
import csv
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

DIAGNOSTIC = re.compile(r"error\([^)]+\)\[([A-Z0-9-]+)\]")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("sources", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    rows = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    rows.writerow(("input", "check", "check_diag", "c17", "c17_diag", "cc", "native"))
    with args.manifest.open() as table, TemporaryDirectory() as temporary:
        work = Path(temporary)
        binary = work / "native"
        c17 = work / "program.c"
        sentinel = b"named output remains intact\n"
        for row in csv.DictReader(table, delimiter="\t"):
            source = args.sources / row["input"]
            c17.write_bytes(sentinel)
            result = []
            for entry in (["--check"], ["--emit-c17-to", c17]):
                run = subprocess.run([args.compiler, *entry, source],
                                     capture_output=True, text=True, timeout=40)
                diagnostic = DIAGNOSTIC.search(run.stderr)
                result.extend((run.returncode, diagnostic[1] if diagnostic else ""))
            if result[2] == 0:
                cc = subprocess.run(["gcc-14", "-std=c17", "-Wall", "-Wextra",
                                     "-Werror", "-Wpedantic", c17, "-o", binary],
                                    capture_output=True, timeout=40)
                if cc.returncode == 0:
                    native = subprocess.run([binary], capture_output=True, timeout=40)
                    result.extend((0, native.returncode))
                else:
                    result.extend((cc.returncode, "-"))
                    sys.stderr.write(cc.stderr.decode())
            else:
                assert c17.read_bytes() == sentinel
                result.extend(("NOT_RUN", "NOT_RUN"))
            rows.writerow((row["input"], *result))


if __name__ == "__main__":
    main()
