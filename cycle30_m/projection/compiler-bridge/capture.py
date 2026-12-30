"""Collect read-only opt-in CHECK trace records for the two fixed fixtures."""
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent

def main():
    compiler = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    output.mkdir()
    for name in ("need", "no-need"):
        proc = subprocess.run(
            [str(compiler), "--check", str(HERE / f"../../fixtures/{name}.nl")],
            env=os.environ | {"PANK_M30_HEAP_TRACE": "1"},
            capture_output=True,
            check=True,
            text=True,
        )
        assert all(line.startswith("M30\t") for line in proc.stderr.splitlines())
        assert proc.stderr, "a successful CHECK does not imply a trace was collected"
        (output / f"{name}.trace.tsv").write_text(proc.stderr)

if __name__ == "__main__":
    main()
