"""Pair the scalar family measurements at the original and repaired commits."""

import json
from pathlib import Path
import subprocess
import sys


def main():
    original, repaired, original_observer, repaired_observer, output = sys.argv[1:]
    output = Path(output)
    output.mkdir()
    for family, input_name in (("all", "original"), ("mixed", "mixed-original")):
        paired = []
        for pin, compiler, observer in (
            ("before", original, original_observer), ("after", repaired, repaired_observer)
        ):
            directory = output / f"{family}-{pin}"
            subprocess.run(
                [sys.executable, "-B", "measure-family.py", f"first/{input_name}.nl", compiler,
                 observer, str(directory)],
                check=True,
            )
            paired.append((directory, json.loads((directory / "results.json").read_text())))

        (old_dir, before), (new_dir, after) = paired
        assert before.keys() == after.keys()
        accepted = []
        rejected = []
        for case, old in before.items():
            new = after[case]
            assert old["source_sha256"] == new["source_sha256"], case
            assert old["status"] == new["status"], case
            assert old["stdout_bytes"] == new["stdout_bytes"] == 0, case
            if old["status"] == 0:
                assert old["stderr_bytes"] == new["stderr_bytes"] == 0, case
                for row in (old, new):
                    assert row["observer"]["status"] == row["observer"]["stderr_bytes"] == 0, case
                    assert len(row["observations"]) == 2, case
                old_status = 3 if family == "all" else 0
                original_marker = f" {family} status={old_status} "
                repaired_marker = f" {family} status=0 "
                assert all(original_marker in line for line in old["observations"]), case
                assert [line.replace(original_marker, repaired_marker)
                        for line in old["observations"]] == new["observations"], case
                accepted.append(case)
            else:
                assert old["status"] == 3, case
                old_error = (old_dir / case / "check.stderr").read_bytes()
                new_error = (new_dir / case / "check.stderr").read_bytes()
                assert old_error.replace(str(old_dir).encode(), str(new_dir).encode()) == new_error, case
                rejected.append(case)
        assert len(accepted) == 11 and len(rejected) == 12, (family, accepted, rejected)
        print(f"{family}: 11 accepted source variants with paired actual-call receipts; "
              "12 unchanged frontend rejections")


if __name__ == "__main__":
    main()
