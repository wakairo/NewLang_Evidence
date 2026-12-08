"""Compare both pins' stdout, diagnostics, and named C17 destinations."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def snapshot(path):
    info = path.stat()
    return [info.st_ino, info.st_size, info.st_mode, info.st_mtime_ns, info.st_ctime_ns]


def main():
    original, fixed, output = sys.argv[1:]
    output = Path(output)
    output.mkdir()
    observed = {
        "unilateral": (Path("first/unilateral.nl"), 4),
        "comparison": (Path("first/contrast.nl"), 4),
        "two-normal-scalars": (Path("source/tests/p2175/two-normal-scalars.nl"), 4),
        "mixed-local-scalars": (Path("source/tests/p2175/mixed-local-scalars.nl"), 4),
        "p990-boundary": (Path("../mixed-edge-repair/first/p990-boundary.nl"), 3),
    }
    for path in sorted(Path("raw/legacy-first").glob("*-*.nl")):
        observed[f"legacy-{path.stem}"] = (path, 4)
    for name in ("opposite-orientation", "normal/remainder", "terminal/equal"):
        row = output.parent / "mixed-local-audit" / name / "input.nl"
        observed[f"mixed-{name.replace('/', '-')}"] = (row, 4)
    for name in ("add-overflow", "subtract-underflow", "multiply-overflow",
                 "divide-zero", "remainder-zero", "mixed-types"):
        row = output.parent / "scalar-replay-audit" / "inside-loan" / name / "input.nl"
        observed[name] = (row, 3)

    reports = {}
    for name, (source, expected_status) in observed.items():
        folder = output / name
        folder.mkdir()
        present = folder / "present.c"
        absent = folder / "absent.c"
        sentinel = b"P2175 existing output remains byte-identical\n"
        present.write_bytes(sentinel)
        os.utime(present, ns=(1720000000123456789, 1720000000123456789))
        expected_stat = snapshot(present)
        oracle = {}
        results = []
        for pin, cli in (("before", original), ("after", fixed)):
            for mode, options in (("stdout", []), ("present", ["--emit-c17-to", str(present)]),
                                  ("absent", ["--emit-c17-to", str(absent)])):
                argv = [cli, *options, str(source)]
                result = subprocess.run(argv, capture_output=True, check=False)
                (folder / f"{pin}-{mode}.stdout").write_bytes(result.stdout)
                (folder / f"{pin}-{mode}.stderr").write_bytes(result.stderr)
                assert result.returncode == expected_status and not result.stdout and result.stderr, argv
                if pin == "before":
                    oracle[mode] = result.stderr
                else:
                    assert result.stderr == oracle[mode], argv
                assert present.read_bytes() == sentinel and snapshot(present) == expected_stat, argv
                assert not absent.exists(), argv
                results.append({"argv": argv, "pin": pin, "mode": mode, "status": result.returncode,
                                "stderr_sha256": hashlib.sha256(result.stderr).hexdigest(),
                                "stdout_bytes": len(result.stdout), "present_stat": snapshot(present),
                                "absent": True})
        reports[name] = {"sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                         "sentinel_sha256": hashlib.sha256(sentinel).hexdigest(),
                         "results": results}
    (output / "receipts.json").write_text(json.dumps(reports, indent=2) + "\n")
    print(f"{len(reports)} inputs compared across two pins and three output destinations")


if __name__ == "__main__":
    main()
