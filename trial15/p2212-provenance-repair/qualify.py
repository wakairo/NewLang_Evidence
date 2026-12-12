import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
final = root / "final"
first = root / "first"
trial = root.parent / "p2212-trial15"
base = "3cd9606a49e28e779a3a4db5c5f0aca4f7d4c25f"
head, tree, old = (final / "candidate.identity").read_text().split()
repo = trial / "source"
assert old == "6755859056a8a0b7c4c6b0c33776de06a69e5124"
assert subprocess.check_output(
    ["git", "rev-parse", "HEAD", "HEAD^{tree}", "HEAD^1", "HEAD~3"], cwd=repo, text=True
).split() == [head, tree, old, base]
assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=repo)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def suite(stem, expected):
    xml = final / f"{stem}.xml"
    tests = ET.parse(xml).getroot()
    cases = tests.findall(".//testcase")
    assert len(cases) == expected and all(c.attrib["status"] == "run" for c in cases)
    assert not any(tests.findall(f".//{kind}") for kind in ("failure", "error", "skipped"))
    return {"passed": len(cases), "junit_sha256": digest(xml)}

def status(path):
    return tuple(int((path / f"{mode}.status").read_text())
                 for mode in ("check", "stdout-c17", "existing", "absent"))

def refusal(path):
    assert status(path) == (0, 4, 4, 4)
    assert not (path / "stdout-c17.stdout").read_bytes()
    assert b"V1-BACKEND-UNSUPPORTED" in (path / "stdout-c17.stderr").read_bytes()
    assert (path / "existing.c").read_bytes() == (path / "sentinel").read_bytes()
    assert not (path / "absent.c").exists()

positives = {
    "bound-old-0", "direct-old-0", "bound-old-1", "direct-old-1",
    "direct-with-scalar-prefix", "direct-with-ref-copy",
    "legacy-unrelated-helper", "legacy-unrelated-writer",
}
new_refusals = {"direct-unrelated-helper", "direct-unrelated-writer"}
prior_refusals = {"bound-unrelated-helper", "bound-unrelated-writer", "direct-extra-change"}
rows = {}
for path in sorted((first / "public-inputs").glob("*.nl")):
    name = path.stem
    old_case, new_case = first / "old-raw" / name, final / "raw" / name
    if name in positives:
        assert status(new_case) == status(old_case) == (0, 0, 0, 0)
        generated = (new_case / "stdout-c17.stdout").read_bytes()
        assert generated and generated == (new_case / "existing.c").read_bytes()
        assert generated == (new_case / "absent.c").read_bytes()
        assert generated == (old_case / "stdout-c17.stdout").read_bytes()
        if name.startswith("legacy-"):
            assert generated == (first / "pre-statement-raw" / name / "stdout-c17.stdout").read_bytes()
    else:
        refusal(new_case)
        if name in new_refusals:
            assert status(old_case) == (0, 0, 0, 0)
        else:
            assert name in prior_refusals
            refusal(old_case)
    rows[name] = {"sha256": digest(path), "bytes": path.stat().st_size,
                  "old_status": status(old_case), "new_status": status(new_case)}
assert set(rows) == positives | new_refusals | prior_refusals

controls = {}
previous = root.parent / "p2212-repair" / "final" / "old-controls"
for path in sorted((final / "original-controls").glob("*/stdout-c17.stdout")):
    if status(path.parent) != (0, 0, 0, 0):
        continue
    assert path.read_bytes() == (previous / path.parent.name / path.name).read_bytes()
    controls[path.parent.name] = digest(path)
assert len(controls) == 7

core = ("bound-old-0", "direct-old-0", "bound-old-1", "direct-old-1")
oom = {}
for profile in ("normal", "address", "undefined"):
    counts = {}
    for name in core:
        output = (final / f"{profile}-{name}-oom.log").read_text()
        match = re.search(r"fail-at-N positions=(\d+)", output)
        assert match and "zero_partial_C=PASS recovery=PASS" in output
        counts[name] = int(match[1])
    oom[profile] = counts

native = {}
for path in sorted((final / "native").glob("*.log")):
    output = path.read_text()
    for name, fixture, index, before, current, sibling in (
        ("bound-old-0", "helper-discard-0", 0, 37, 149, 202),
        ("direct-old-0", "helper-discard-direct-0", 0, 37, 149, 202),
        ("bound-old-1", "helper-discard-copy-1", 1, 83, 9, 174),
        ("direct-old-1", "helper-discard-direct-1", 1, 83, 9, 174),
    ):
        assert (f"{fixture} {rows[name]['sha256']} index={index} old={before} "
                f"current={current} sibling={sibling} one-change scope-closed "
                "helper-exit caller-copy") in output
    for name in new_refusals | {"bound-unrelated-writer", "direct-extra-change"}:
        assert f"{name} V1-BACKEND-UNSUPPORTED no-clobber=PASS" in output
    for name in ("legacy-unrelated-helper", "legacy-unrelated-writer"):
        assert f"{name} legacy direct native PASS" in output
    assert "incompatible-width rejected" in output
    native[path.stem] = digest(path)
assert set(native) == {"gcc-O0", "gcc-O2", "clang-O0", "clang-O2"}

evidence = {
    "owner": "P6", "issue": 2212, "base": base, "old_head": old, "head": head,
    "tree": tree, "parents": [old], "source_rows": rows, "native": native,
    "repair_paths": len((final / "repair.paths").read_text().splitlines()),
    "repair_diff_bytes": (final / "repair.diff").stat().st_size,
    "repair_diff_sha256": digest(final / "repair.diff"),
    "combined_paths": len((final / "combined.paths").read_text().splitlines()),
    "combined_diff_bytes": (final / "combined.diff").stat().st_size,
    "combined_diff_sha256": digest(final / "combined.diff"),
    "normal": suite("normal-full", 1500),
    "address_leak": suite("address", 17),
    "undefined": suite("undefined", 17),
    "swept_oom_positions": oom,
    "named_oom": json.loads((final / "named-oom" / "report.json").read_text()),
    "byte_identical_original_c": controls,
    "unrun_local": ["LLVM integration", "full sanitizer suites"],
}
assert evidence["repair_paths"] == 2 and evidence["combined_paths"] == 11
(final / "qualification.json").write_text(json.dumps(evidence, indent=2) + "\n")
print(head, tree, old, base)
print({profile: evidence[profile]["passed"] for profile in ("normal", "address_leak", "undefined")})
print(oom)
