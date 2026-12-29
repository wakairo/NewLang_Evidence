#!/usr/bin/env python3
"""Compare completed CTest logs to the configured inventory."""
import argparse
import json
import re
from pathlib import Path

COMPLETION = re.compile(
    r"^\s*(\d+)/(\d+)\s+Test\s+#\s*(\d+):\s+(\S+)\s+\.+\s*"
    r"(.+?)\s+(\d+(?:\.\d+)?) sec$", re.MULTILINE
)
RESULT = re.compile(
    r"^\d+% tests passed, (\d+) tests failed out of (\d+)$", re.MULTILINE
)
ELAPSED = re.compile(r"^Total Test time \(real\) =\s+(\d+(?:\.\d+)?) sec$",
                     re.MULTILINE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--select", default=".*",
                        help="select only test names matching this pattern")
    args = parser.parse_args()

    registered = {
        number: test["name"]
        for number, test in enumerate(json.loads(args.inventory.read_text())["tests"], 1)
        if re.fullmatch(args.select, test["name"])
    }
    log = args.log.read_text()
    rows = COMPLETION.findall(log)
    failures, total = map(int, RESULT.search(log).groups())
    elapsed = ELAPSED.search(log).group(1)
    if len(rows) != total or total != len(registered):
        raise SystemExit(f"{len(rows)} observed, {total} reported, {len(registered)} registered")
    seen = set()
    failed = 0
    output = ["completion\tregistration\ttest\tstatus\tseconds"]
    for ordinal, count, number, test, status, duration in rows:
        index = int(number)
        if (int(count) != total or int(ordinal) != len(output) or index in seen
                or registered.get(index) != test):
            raise SystemExit(f"unexpected test result at {ordinal}/{count}: {number} {test}")
        seen.add(index)
        failed += status != "Passed"
        output.append("\t".join((ordinal, number, test, status, duration)))
    if failed != failures:
        raise SystemExit(f"observed {failed} failures, CTest reported {failures}")
    args.output.write_text("\n".join(output) + "\n")
    print(f"Completed {total} of {len(registered)} registered. Failed {failed}. Wall {elapsed} seconds.")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
