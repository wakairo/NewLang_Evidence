"""Measure selected local mixed edges and preserve their legacy C17 boundary."""

import json
from pathlib import Path
import runpy
import subprocess
import sys


cases = runpy.run_path("measure-family.py")["CASES"]
normal = "        loan_write(destination@mode) { |slot| replace(slot, u8(173)) }\n"
terminal = "        return unit;\n"
comparison = "        usize(1) < usize(4);\n"


def capture(argv, prefix):
    result = subprocess.run(argv, capture_output=True, check=False)
    prefix.with_suffix(".stdout").write_bytes(result.stdout)
    prefix.with_suffix(".stderr").write_bytes(result.stderr)
    return result


def run_pair(output, source, expected_normal, original, fixed,
             original_observer, fixed_observer, changed):
    output.mkdir(parents=True)
    input_file = output / "input.nl"
    input_file.write_text(source)
    results = []
    for pin, cli, observer in (
        ("before", original, original_observer), ("after", fixed, fixed_observer)
    ):
        prefix = output / pin
        check = capture([cli, "--check", str(input_file)], prefix.with_name(f"{pin}-check"))
        emit = capture([cli, str(input_file)], prefix.with_name(f"{pin}-emit"))
        row = [check, emit]
        if check.returncode == 0:
            measured = capture([observer, str(input_file)], prefix.with_name(f"{pin}-observe"))
            assert measured.returncode == 0 and not measured.stderr, str(output)
            assert f"normal={expected_normal} changes=1".encode() in measured.stdout, str(output)
            assert b"layout=1" in measured.stdout and b"getter=1" in measured.stdout, str(output)
            row.append(measured)
        results.append(row)
    before, after = results
    for old, new in zip(before[:2], after[:2]):
        assert (old.returncode, old.stdout, old.stderr) == (new.returncode, new.stdout, new.stderr), str(output)
    if before[0].returncode != 0:
        assert before[0].returncode == 3 and before[1].returncode == 3, str(output)
        assert not (before[0].stdout or before[1].stdout), str(output)
        return {"CHECK": 3, "C17": 3}
    assert not (before[0].stdout or before[0].stderr), str(output)
    if changed:
        assert b"status=3" in before[2].stdout and b"status=0" in after[2].stdout, str(output)
        assert before[2].stdout.replace(b"status=3", b"status=0") == after[2].stdout, str(output)
        assert before[1].returncode == 4 and not before[1].stdout, str(output)
    else:
        assert b"status=0" in before[2].stdout and before[2].stdout == after[2].stdout, str(output)
    return {"CHECK": 0, "C17": before[1].returncode,
            "before": before[2].stdout.decode(), "after": after[2].stdout.decode()}


def main():
    original, fixed, original_observer, fixed_observer, output = sys.argv[1:]
    root = Path(output)
    root.mkdir()
    source = Path("source/tests/p2095/decoder.nl").read_text()
    assert source.count(normal) == source.count(terminal) == 1
    combined = source.replace(normal, comparison + normal).replace(terminal, comparison + terminal)
    registered = Path("source/tests/p2175/mixed-local-scalars.nl").read_text()
    assert combined == registered
    profiles = [("control", source, 1, False), ("combined", combined, 1, True)]
    swapped = combined.replace(terminal, "<temporary>\n").replace(normal, terminal)
    profiles.append(("opposite-orientation", swapped.replace("<temporary>\n", normal), 0, True))
    for role, anchor in (("normal", normal), ("terminal", terminal)):
        for name, operation in cases.items():
            profiles.append((f"{role}/{name}", source.replace(anchor, f"        {operation}\n" + anchor),
                             1, True))

    observations = {}
    for name, text, normal_arm, changed in profiles:
        observations[name] = run_pair(root / name, text, normal_arm, original, fixed,
                                      original_observer, fixed_observer, changed)
    (root / "receipts.json").write_text(json.dumps(observations, indent=2) + "\n")
    for role in ("normal", "terminal"):
        subset = [row for name, row in observations.items() if name.startswith(role + "/")]
        passed = sum(row["CHECK"] == 0 for row in subset)
        print(f"{role}: {passed} repaired scalar receipts, {len(subset) - passed} unchanged refusals")
        assert passed == 12


if __name__ == "__main__":
    main()
