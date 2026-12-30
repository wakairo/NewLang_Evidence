"""Record the no-callee-body observer over the frozen public input list."""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryFile
import time


PROBE = re.compile(r"^PROBE (\S+) (told|needs-body|leaf) (\S+)$", re.MULTILINE)
BODY = re.compile(r"^PROBE-BODY (\S+)$", re.MULTILINE)
DIAGNOSTIC = re.compile(r"error\([^\n]*?\)\[([^\]]+)\]")


def check(compiler, source, body_only):
    environment = os.environ.copy()
    environment["LC_ALL"] = "C"
    if body_only:
        environment["P24_MEASURE_BODIES_ONLY"] = "1"
    else:
        environment.pop("P24_MEASURE_BODIES_ONLY", None)
    start = time.monotonic()
    with TemporaryFile() as stderr:
        with subprocess.Popen([compiler, "--check", source], env=environment,
                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=stderr) as process:
            while True:
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    exit_code = os.waitstatus_to_exitcode(status)
                    process.returncode = exit_code
                    break
                if time.monotonic() - start > 90:
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                    process.returncode = os.waitstatus_to_exitcode(status)
                    exit_code = 124
                    break
                time.sleep(0.002)
        wall = time.monotonic() - start
        stderr.seek(0)
        text = stderr.read().decode("utf-8", errors="replace")
    diagnostic = DIAGNOSTIC.search(text)
    return {
        "exit": exit_code,
        "diagnostic": diagnostic.group(1) if diagnostic else "-",
        "wall_seconds": round(wall, 6),
        "user_seconds": usage.ru_utime,
        "system_seconds": usage.ru_stime,
        "peak_rss_kib": usage.ru_maxrss,
        "definitions": PROBE.findall(text),
        "bodies_checked": BODY.findall(text),
        "specialized": any(line == "PROBE-SPECIALIZED" for line in text.splitlines()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--variant", nargs=2, action="append", required=True,
                        metavar=("NAME", "COMPILER"))
    args = parser.parse_args()
    counts = Counter()
    with args.inventory.open() as inventory, args.output.open("w") as output:
        for index, row in enumerate(csv.DictReader(inventory, delimiter="\t")):
            source = args.source_dir / (row["blob"][:16] + ".nl")
            # Alternate which compiler goes first on each original input.
            variants = args.variant if index % 2 == 0 else reversed(args.variant)
            for name, compiler in variants:
                result = check(compiler, source, name == "bodies-only")
                result.update(variant=name, subject=row["subject"], blob=row["blob"],
                              expected_exit=int(row["exit"]), index=index,
                              expected_definitions=int(row["advised_definitions"]))
                print(json.dumps(result, separators=(",", ":")), file=output, flush=True)
                counts[name, result["exit"]] += 1
            if (index + 1) % 100 == 0:
                print(f"{index + 1} original inputs",
                      sorted(counts.items()), flush=True)
    print(sorted(counts.items()))


if __name__ == "__main__":
    main()
