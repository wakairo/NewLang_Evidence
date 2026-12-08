"""Verify original and repaired emit refusal without touching the named output."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def stat(path):
    receipt = path.stat()
    return [receipt.st_ino, receipt.st_size, receipt.st_mode, receipt.st_mtime_ns, receipt.st_ctime_ns]


def main():
    original, repaired, output = sys.argv[1:]
    output = Path(output)
    output.mkdir()
    inputs = {name: Path("first") / f"{name}.nl"
              for name in ("original", "comparison", "mixed-original", "mixed-comparison")}
    inputs["all-return-scalars"] = Path("source/tests/p2175/all-return-scalars.nl")
    inputs["p990-boundary"] = Path("../mixed-edge-repair/first/p990-boundary.nl")
    for name in ("mixed-types", "add-overflow", "subtract-underflow", "multiply-overflow",
                 "divide-zero", "remainder-zero"):
        inputs[name] = output.parent / "family-audit/all-before" / name / "input.nl"

    records = {}
    for name, source in inputs.items():
        case = output / name
        case.mkdir()
        sentinel = b"P2175 existing output must remain untouched\n"
        existing = case / "existing.c"
        absent = case / "absent.c"
        existing.write_bytes(sentinel)
        os.utime(existing, ns=(1720000000123456789, 1720000000123456789))
        expected_stat = stat(existing)
        expected_status = 4 if name in tuple(inputs)[:5] else 3
        original_diagnostics = {}
        observations = []
        for pin, compiler in (("before", original), ("after", repaired)):
            for mode, options in (("stdout", []), ("existing", ["--emit-c17-to", str(existing)]),
                                  ("absent", ["--emit-c17-to", str(absent)])):
                argv = [compiler, *options, str(source)]
                start = time.time_ns()
                result = subprocess.run(argv, capture_output=True, check=False)
                end = time.time_ns()
                (case / f"{pin}-{mode}.stdout").write_bytes(result.stdout)
                (case / f"{pin}-{mode}.stderr").write_bytes(result.stderr)
                assert result.returncode == expected_status and not result.stdout and result.stderr, argv
                if pin == "before":
                    original_diagnostics[mode] = result.stderr
                else:
                    assert result.stderr == original_diagnostics[mode], argv
                assert existing.read_bytes() == sentinel and stat(existing) == expected_stat, argv
                assert not absent.exists(), argv
                observations.append({
                    "pin": pin, "mode": mode, "argv": argv, "status": result.returncode,
                    "started_ns": start, "finished_ns": end, "stdout_bytes": len(result.stdout),
                    "stderr_sha256": hashlib.sha256(result.stderr).hexdigest(),
                    "existing_inode_size_mode_mtime_ctime": stat(existing), "absent": True,
                })
        records[name] = {"source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                         "sentinel_sha256": hashlib.sha256(sentinel).hexdigest(),
                         "observations": observations}
    (output / "receipts.json").write_text(json.dumps(records, indent=2) + "\n")
    print(f"{len(records)} inputs, two pins and three output modes; diagnostics, stdout, and named output verified")


if __name__ == "__main__":
    main()
