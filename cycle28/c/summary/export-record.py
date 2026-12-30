#!/usr/bin/env python3
"""Export a single actual compiler audit summary for a lab consumer."""
import json
import sys
from pathlib import Path

trace, name, output = sys.argv[1:]
records = [json.loads(line) for line in Path(trace).read_text().splitlines()]
rows = [row for row in records if row.get("function") == name]
if len(rows) != 1 or not rows[0]["collected"] or rows[0]["unused"] is not None:
    raise SystemExit("no complete compiler record")
Path(output).write_text(json.dumps(rows[0], indent=2) + "\n")
