#!/usr/bin/env python3
"""Try one rechecked field-access edit on a separate source file."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

FIELD = re.compile(r"(?<![A-Za-z0-9_@.])([A-Za-z_][A-Za-z_0-9]*)\.([A-Za-z_][A-Za-z_0-9]*)(?![A-Za-z0-9_])")


def check(compiler, source):
    return subprocess.run(
        [str(compiler), "--check", str(source)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def field_edit(source, diagnostic):
    location = re.fullmatch(
        re.escape(str(source))
        + r":([1-9][0-9]*):([1-9][0-9]*)-[1-9][0-9]*:[1-9][0-9]*: error\(unsupported\)\[SOURCE-DOT-RESERVED\]: .+",
        diagnostic,
    )
    if not location:
        return None

    lines = source.read_bytes().splitlines(keepends=True)
    row, column = (int(v) - 1 for v in location.groups())
    if row >= len(lines) or not lines[row].isascii():
        return None

    line = lines[row].decode("ascii")
    field = next((match for match in FIELD.finditer(line) if match.end(1) == column), None)
    if field is None or field[2] == "len":
        return None

    lines[row] = (line[:column] + "@" + line[column + 1:]).encode("ascii")
    return b"".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compiler, source = args.compiler.resolve(), args.input.resolve()

    refusal = check(compiler, source)
    errors = [line for line in refusal.stderr.splitlines() if ": error(" in line]
    edit = field_edit(source, errors[0]) if refusal.returncode == 3 and len(errors) == 1 else None
    if edit is None:
        print("no unambiguous field edit")
        return 2

    with tempfile.TemporaryDirectory(prefix=".field-fix-", dir=source.parent) as directory:
        provisional = Path(directory) / source.name
        provisional.write_bytes(edit)
        if check(compiler, provisional).returncode:
            print("edit failed the compiler recheck")
            return 3

    with args.output.open("xb") as output:
        output.write(edit)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
