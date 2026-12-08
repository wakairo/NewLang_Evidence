"""Measure the retained Return witness over the existing registration budget."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path


input_dir, output, compiler = map(Path, sys.argv[1:])
output.mkdir()
two_fields = (input_dir / "all-return-mixed-sibling.nl").read_bytes()
declared = b"struct PortState { mode: u8, sibling: usize }"
constructed = b"PortState { mode: u8(12), sibling: usize(95) }"
assert two_fields.count(declared) == two_fields.count(constructed) == 1
rows = []
for count in range(1, 18):
    if count == 1:
        source = (input_dir / "all-return-one-field.nl").read_bytes()
    else:
        fields = ["tag" if index == 2 else f"tag{index}"
                  for index in range(2, count)]
        members = "".join(f", {name}: u8" for name in fields).encode()
        values = "".join(f", {name}: u8(7)" for name in fields).encode()
        source = two_fields.replace(declared, declared[:-2] + members + b" }")
        source = source.replace(constructed, constructed[:-2] + values + b" }")
    if count == 3:
        assert source == (input_dir / "all-return-three-fields.nl").read_bytes()
    stem = output / f"fields-{count:02}"
    file = stem.with_suffix(".nl")
    file.write_bytes(source)
    argv = [str(compiler), "--check", str(file)]
    result = subprocess.run(argv, capture_output=True)
    stem.with_suffix(".stdout").write_bytes(result.stdout)
    stem.with_suffix(".stderr").write_bytes(result.stderr)
    rows.append({
        "count": count,
        "argv": argv,
        "source_bytes": len(source),
        "source_sha256": hashlib.sha256(source).hexdigest(),
        "check": result.returncode,
        "diagnostic": result.stderr.decode(),
    })
    assert not result.stdout
    if count <= 16:
        assert result.returncode == 0 and not result.stderr, rows[-1]
    else:
        assert result.returncode == 3 and b"P3-RESOURCE-LIMIT" in result.stderr
(output / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
print("CHECK accepted field counts 1–16; count 17 reached P3-RESOURCE-LIMIT")
