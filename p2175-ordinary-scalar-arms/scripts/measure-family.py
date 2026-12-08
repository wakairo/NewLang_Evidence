"""Record independent CLI and public validator observations per scalar family."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys


CASES = {
    "add": "usize(8) + usize(3);",
    "subtract": "usize(8) - usize(3);",
    "multiply": "usize(8) * usize(3);",
    "divide": "let dividend = usize(19);\n        dividend / usize(4);",
    "remainder": "let dividend = usize(19);\n        dividend % usize(4);",
    "equal": "usize(3) == usize(3);",
    "unequal": "usize(3) != usize(3);",
    "less": "usize(1) < usize(4);",
    "less-equal": "usize(4) <= usize(4);",
    "greater": "usize(3) > usize(4);",
    "greater-equal": "usize(4) >= usize(4);",
    "bound-comparison": "let lhs = usize(2);\n        let result = lhs < usize(5);\n        result;",
    "nested-known-add": "usize(2) + usize(3) + usize(5);",
    "byte-roundtrip": "let source = u8(13);\n        let octet = byte(source);\n        u8(octet);",
    "widen": "let source = u8(13);\n        usize(source);",
    "narrow": "let source = usize(13);\n        u8(source);",
    "add-overflow": "usize(18446744073709551615) + usize(1);",
    "subtract-underflow": "usize(3) - usize(8);",
    "multiply-overflow": "usize(18446744073709551615) * usize(2);",
    "divide-zero": "let dividend = usize(19);\n        dividend / usize(0);",
    "remainder-zero": "let dividend = usize(19);\n        dividend % usize(0);",
    "mixed-types": "u8(4) < usize(4);",
    "uintptr": "let coordinate = usize(4);\n        uintptr(coordinate);",
}


def capture(argv, prefix):
    result = subprocess.run(argv, capture_output=True, check=False)
    prefix.with_suffix(".stdout").write_bytes(result.stdout)
    prefix.with_suffix(".stderr").write_bytes(result.stderr)
    return {"command": argv, "status": result.returncode,
            "stdout_bytes": len(result.stdout), "stderr_bytes": len(result.stderr)}


def main():
    source, compiler, observer, output = map(Path, sys.argv[1:])
    output.mkdir()
    original = source.read_text()
    replace = "        replace(destination, u8(88));\n"
    assert original.count(replace) == 1
    results = {}
    for name, expression in CASES.items():
        row = output / name
        row.mkdir()
        text = original.replace(replace, f"        {expression}\n{replace}", 1)
        fixture = row / "input.nl"
        fixture.write_text(text)
        result = capture([str(compiler), "--check", str(fixture)], row / "check")
        result["source_bytes"] = len(fixture.read_bytes())
        result["source_sha256"] = hashlib.sha256(fixture.read_bytes()).hexdigest()
        result["first_diagnostic"] = (row / "check.stderr").read_text().strip()
        if result["status"] == 0:
            result["observer"] = capture([str(observer), str(fixture)], row / "observer")
            result["observations"] = (row / "observer.stdout").read_text().splitlines()
        results[name] = result
        print(name, result["status"], result.get("observations", result["first_diagnostic"]))
    (output / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
