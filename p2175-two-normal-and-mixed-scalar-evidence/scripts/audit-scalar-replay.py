"""Pair exact public CHECK and field validation across ordinary arm positions."""

import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys


CASES = runpy.run_path("measure-family.py")["CASES"]
LOAN = "        loan_write(station@rate) { |changed| replace(changed, u8(67)) }\n"
READ = "        station@rate\n"


def insert(source, location, expression):
    assert source.count(LOAN) == source.count(READ) == 1
    if location == "change-arm":
        return source.replace(LOAN, f"        {expression}\n" + LOAN)
    if location == "read-arm":
        return source.replace(READ, f"        {expression}\n" + READ)
    lines = ("    " + line if i else "            " + line
             for i, line in enumerate(expression.splitlines()))
    items = "\n".join(lines)
    return source.replace(
        LOAN,
        "        loan_write(station@rate) { |changed|\n"
        f"{items}\n"
        "            replace(changed, u8(67))\n"
        "        }\n",
    )


def capture(argv, prefix):
    result = subprocess.run(argv, capture_output=True, check=False)
    prefix.with_suffix(".stdout").write_bytes(result.stdout)
    prefix.with_suffix(".stderr").write_bytes(result.stderr)
    return {"command": argv, "status": result.returncode,
            "stdout_bytes": len(result.stdout), "stderr_bytes": len(result.stderr)}


def paired_status(old, new):
    before = old.splitlines()
    assert sum("getter=1 status=3" in line for line in before) == 2, old
    assert sum("event_status=3" in line for line in before) == 2, old
    assert old.replace("status=3", "status=0") == new, (old, new)


def main():
    base_cli, fixed_cli, base_observer, fixed_observer, destination = sys.argv[1:]
    root = Path(destination)
    root.mkdir()
    source = Path("first/unilateral.nl").read_text()
    outcomes = []
    errors = []
    for location in ("change-arm", "read-arm", "inside-loan"):
        accepted = []
        rejected = []
        for name, expression in CASES.items():
            folder = root / location / name
            folder.mkdir(parents=True)
            fixture = folder / "input.nl"
            fixture.write_text(insert(source, location, expression))
            row = {"location": location, "family": name,
                   "source_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest()}
            for pin, cli, observer in (
                ("before", base_cli, base_observer), ("after", fixed_cli, fixed_observer)
            ):
                check = capture([cli, "--check", str(fixture)], folder / f"{pin}-check")
                row[pin] = {"check": check}
                if check["status"] == 0:
                    receipt = capture([observer, str(fixture)], folder / f"{pin}-observe")
                    row[pin]["observer"] = receipt
            outcomes.append(row)
            try:
                old, new = row["before"], row["after"]
                assert old["check"]["status"] == new["check"]["status"], row
                assert old["check"]["stdout_bytes"] == new["check"]["stdout_bytes"] == 0, row
                assert (folder / "before-check.stderr").read_bytes() == (
                    folder / "after-check.stderr").read_bytes(), row
                if old["check"]["status"] == 0:
                    for check in (old["observer"], new["observer"]):
                        assert check["status"] == check["stderr_bytes"] == 0, row
                    paired_status((folder / "before-observe.stdout").read_text(),
                                  (folder / "after-observe.stdout").read_text())
                    accepted.append(name)
                else:
                    assert old["check"]["status"] == 3, row
                    rejected.append(name)
            except AssertionError as error:
                errors.append((location, name, str(error)))
        print(location, "accepted", len(accepted), accepted, "unchanged refusals",
              len(rejected), rejected)
    (root / "results.json").write_text(json.dumps(
        {"outcomes": outcomes, "errors": errors}, indent=2) + "\n")
    assert not errors, errors


if __name__ == "__main__":
    main()
