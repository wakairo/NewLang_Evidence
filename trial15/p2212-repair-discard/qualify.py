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
assert old == "8e9d1e47f0ba80ef1d52f22784fbc0ec80fb255a"
assert subprocess.check_output(
    ["git", "rev-parse", "HEAD", "HEAD^{tree}", "HEAD^1", "HEAD^^"], cwd=repo, text=True
).split() == [head, tree, old, base]
assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=repo)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def suite(stem, expected):
    xml = final / f"{stem}.xml"
    tests = ET.parse(xml).getroot()
    cases = tests.findall(".//testcase")
    assert len(cases) == expected and not tests.findall(".//skipped")
    failed = [c for c in cases if c.find("failure") is not None or c.find("error") is not None]
    assert all(c.attrib["status"] == "run" for c in cases if c not in failed)
    result = {"passed": len(cases), "junit_sha256": digest(xml)}
    if stem == "normal-full":
        names = sorted(case.attrib["name"] for case in failed)
        assert names == ["p1184_native.integration", "p1208_combined_source.unit",
                         "p1208_oom.unit", "p1227_oom.unit"]
        assert all("FileExistsError: [Errno 17]" in (c.findtext("system-out") or "")
                   for c in failed)
        replay = final / "normal-retry.xml"
        replay_tests = ET.parse(replay).getroot()
        retried = replay_tests.findall(".//testcase")
        assert sorted(t.attrib["name"] for t in retried) == sorted(names + ["p1227_c283_alias_oom.unit"])
        assert all(c.attrib["status"] == "run" for c in retried)
        assert not any(replay_tests.findall(f".//{status}") for status in ("failure", "error", "skipped"))
        assert (final / "p1227-fresh.status").read_text() == "0\n"
        assert (final / "p1184-fresh.status").read_text() == "0\n"
        assert (final / "p1208-fresh.status").read_text() == "0\n"
        assert not (final / "p1184-fresh.stderr").read_bytes()
        assert not (final / "p1208-fresh.stderr").read_bytes()
        output = (final / "p1227-fresh.stdout").read_text()
        count = re.search(r"P1227 reached exact-OOM/rollback/retry/named-no-clobber PASS (\d+)", output)
        assert count and not (final / "p1227-fresh.stderr").read_bytes()
        c283 = next(c for c in cases if c.attrib["name"] == "p1227_c283_alias_oom.unit")
        assert "alias every emit/named OOM + newly reached CHECK static-site OOM PASS" in (
            c283.findtext("system-out") or ""
        )
        p1208 = next(c for c in retried if c.attrib["name"] == "p1208_oom.unit")
        assert "PASS" in (p1208.findtext("system-out") or "")
        exe = trial / "build" / "p1227_oom"
        assert (final / "binary-before-injection.sha256").read_text().strip() == digest(exe)
        result.update(first_suite_passed=len(cases) - len(failed),
                      fresh_retry_junit_sha256=digest(replay), recovered={
            "p1227_oom.unit": {"positions": int(count[1]),
                               "stdout_sha256": digest(final / "p1227-fresh.stdout")},
            "p1184_native.integration": {"stdout_sha256": digest(final / "p1184-fresh.stdout")},
            "p1208_combined_source.unit": {"stdout_sha256": digest(final / "p1208-fresh.stdout")},
            "p1208_oom.unit": {"replay": "PASS"},
        })
    else:
        assert not failed
    return result

def status(path):
    return tuple(int((path / f"{mode}.status").read_text())
                 for mode in ("check", "stdout-c17", "existing", "absent"))

def refusal(path):
    assert status(path) == (0, 4, 4, 4)
    assert not (path / "stdout-c17.stdout").read_bytes()
    assert b"V1-BACKEND-UNSUPPORTED" in (path / "stdout-c17.stderr").read_bytes()
    assert (path / "existing.c").read_bytes() == (path / "sentinel").read_bytes()
    assert not (path / "absent.c").exists()

rows = {}
for path in sorted((first / "public-inputs").glob("*.nl")):
    name = path.stem
    refusal(first / "public-raw-base" / name)
    refusal(first / "public-raw-old" / name)
    new = final / "raw" / name
    if name == "helper-discard-equal-other":
        refusal(new)
    else:
        assert status(new) == (0, 0, 0, 0)
        c = (new / "stdout-c17.stdout").read_bytes()
        assert c and (new / "existing.c").read_bytes() == c == (new / "absent.c").read_bytes()
        trace = (first / "diagnostic" / f"{name}.owned.stderr").read_text()
        assert "precision_limit=1; writer=0" in trace
    rows[name] = {"source_sha256": digest(path), "bytes": path.stat().st_size,
                  "old_status": [0, 4, 4, 4], "new_status": status(new)}

oom = {}
for profile in ("normal", "address", "undefined"):
    cases = {}
    for name in ("helper-discard-0", "helper-discard-copy-1"):
        result = (final / f"{profile}-{name}-oom.log").read_text()
        counts = re.search(r"fail-at-N positions=(\d+)", result)
        assert counts and "zero_partial_C=PASS recovery=PASS" in result
        cases[name] = int(counts[1])
    oom[profile] = cases

controls = {}
for old_c in sorted((final / "old-controls").glob("*/stdout-c17.stdout")):
    if (old_c.parent / "stdout-c17.status").read_text() != "0\n":
        continue
    name = old_c.parent.name
    assert old_c.read_bytes() == (trial / "final" / "raw" / name / old_c.name).read_bytes()
    controls[name] = digest(old_c)
assert len(controls) == 7

native = {}
for path in sorted((final / "native").glob("*.log")):
    output = path.read_text()
    for case, index, old_value, current, sibling in (
        ("helper-discard-0", 0, 37, 149, 202),
        ("helper-discard-copy-1", 1, 83, 9, 174),
        ("helper-discard-direct-0", 0, 37, 149, 202),
    ):
        source_sha = rows[case]["source_sha256"]
        assert (f"{case} {source_sha} index={index} old={old_value} "
                f"current={current} sibling={sibling} one-change scope-closed "
                "helper-exit caller-copy") in output
    assert "discard-equal-other V1-BACKEND-UNSUPPORTED no-clobber=PASS" in output
    assert "incompatible-width rejected" in output
    native[path.stem] = digest(path)

evidence = {
    "owner": "P6",
    "issue": 2212,
    "base": base,
    "old_head": old,
    "head": head,
    "tree": tree,
    "parents": [old],
    "repair_paths": len((final / "repair.paths").read_text().splitlines()),
    "repair_diff_bytes": (final / "repair.diff").stat().st_size,
    "repair_diff_sha256": digest(final / "repair.diff"),
    "combined_paths": len((final / "combined.paths").read_text().splitlines()),
    "combined_diff_bytes": (final / "combined.diff").stat().st_size,
    "combined_diff_sha256": digest(final / "combined.diff"),
    "rows": rows,
    "normal": suite("normal-full", 1500),
    "address_leak": suite("address", 17),
    "undefined": suite("undefined", 17),
    "native": native,
    "public_perturbations": json.loads((final / "screen.json").read_text()),
    "swept_oom_positions": oom,
    "named_oom": json.loads((final / "named-oom" / "report.json").read_text()),
    "byte_identical_generated_c": controls,
    "unrun_local": ["LLVM integration", "full sanitizer suites"],
}
assert len(evidence["native"]) == 4
assert evidence["repair_paths"] == 5
(final / "qualification.json").write_text(json.dumps(evidence, indent=2) + "\n")
print(head, tree, old, base)
print({profile: evidence[profile]["passed"] for profile in ("normal", "address_leak", "undefined")})
print(oom)
