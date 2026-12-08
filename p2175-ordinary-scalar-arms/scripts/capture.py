#!/usr/bin/env python3
"""Capture one compiler invocation without rewriting its stdout/stderr."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def main() -> int:
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        raise SystemExit("usage: capture.py PREFIX -- COMMAND [ARG ...]")

    prefix = Path(sys.argv[1])
    command = sys.argv[3:]
    prefix.parent.mkdir(parents=True, exist_ok=True)
    started = time.time_ns()
    result = subprocess.run(command, capture_output=True, check=False)
    finished = time.time_ns()
    prefix.with_suffix(".stdout").write_bytes(result.stdout)
    prefix.with_suffix(".stderr").write_bytes(result.stderr)
    record = {
        "command": command,
        "started_ns": started,
        "finished_ns": finished,
        "returncode": result.returncode,
        "stdout_bytes": len(result.stdout),
        "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
        "stderr_bytes": len(result.stderr),
        "stderr_sha256": hashlib.sha256(result.stderr).hexdigest(),
    }
    prefix.with_suffix(".json").write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(record, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
