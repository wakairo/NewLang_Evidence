"""Replay the frozen release-boundary controls on the exact final compiler."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

evidence, compiler = (Path(arg).resolve() for arg in sys.argv[1:])
legacy = evidence / "six-legacy"
scope = evidence / "scope-failures"
output = evidence / "fixed-native" / "preserved-boundaries"
output.mkdir()
cases = []
for row in json.loads((scope / "comparison.json").read_text()):
    baseline = row["base"]
    code = re.search(r"\[([A-Z0-9-]+)\]", baseline["named"][2]).group(1)
    cases.append((row["name"], scope / row["name"] / "source.pank", row,
                  baseline["check"][0], baseline["named"][0], code))
for row in json.loads((legacy / "comparison.json").read_text()):
    name = row["source"].split("/")[0]
    if name == "p1188":
        continue  # Its six frozen negative controls are listed separately.
    status, code, _ = row["base"][0]["check"]
    cases.append((name, legacy / name / "source.nl", row, status, status, code))
for row in json.loads((legacy / "c254-negative-comparison.json").read_text()):
    name = "c254-" + row["name"]
    cases.append((name, legacy / name / "source.nl", row, 3, 3, row["diagnostic"]))

receipt = []
for name, original, row, check_status, emit_status, expected_code in cases:
    directory = output / name
    directory.mkdir()
    data = original.read_bytes()
    assert len(data) == row["bytes"] and sha256(data).hexdigest() == row["sha256"]
    source = directory / original.name
    source.write_bytes(data)
    existing = directory / "existing.c"
    absent = directory / "absent.c"
    sentinel = b"/* retain on refusal */\n"
    existing.write_bytes(sentinel)
    phases = {
        "check": ([compiler, "--check", source], check_status),
        "emit": ([compiler, source], emit_status),
        "named": ([compiler, "--emit-c17-to", existing, source], emit_status),
        "absent": ([compiler, "--emit-c17-to", absent, source], emit_status),
    }
    actual = {}
    for phase, (command, status) in phases.items():
        result = subprocess.run(command, capture_output=True, check=False)
        (directory / f"{phase}.command").write_text(json.dumps(list(map(str, command))) + "\n")
        (directory / f"{phase}.stdout").write_bytes(result.stdout)
        (directory / f"{phase}.stderr").write_bytes(result.stderr)
        (directory / f"{phase}.status").write_text(f"{result.returncode}\n")
        assert result.returncode == status and not result.stdout, (name, phase, result)
        if status:
            assert f"[{expected_code}]".encode() in result.stderr, (name, phase, result.stderr)
        actual[phase] = result.returncode
    assert existing.read_bytes() == sentinel and not absent.exists(), name
    receipt.append(dict(name=name, sha256=row["sha256"], status=actual, code=expected_code,
                        stdout_bytes=0, existing_retained=True, absent_stays_absent=True))
(output / "comparison.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(f"{len(receipt)} original refusal boundaries match, with phase and both named-output conditions")
