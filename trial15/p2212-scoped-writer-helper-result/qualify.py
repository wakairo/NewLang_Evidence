import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
first = root / "first"
final = root / "final"
head, tree, base = (final / "candidate.identity").read_text().split()
worktree = root / "source"
sealed = subprocess.check_output(
    ["git", "rev-parse", "HEAD", "HEAD^{tree}", "HEAD^1"], cwd=worktree, text=True
)
assert sealed.split() == [head, tree, base]
assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=worktree)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qualified(label, name):
    suite = ET.parse(final / f"{name}.xml").getroot()
    cases = suite.findall(".//testcase")
    failures = suite.findall(".//failure") + suite.findall(".//error")
    skipped = suite.findall(".//skipped")
    assert cases and not failures and not skipped, (name, len(cases), len(failures), len(skipped))
    status = {
        "configuration": label,
        "passed": len(cases),
        "listing_sha256": digest(final / f"{name}.xml"),
        "sweep_positions": {
            case.attrib["name"]: int(match[1])
            for case in cases
            if case.attrib["name"].startswith("p2212_")
            and (match := re.search(r"fail-at-N positions=(\d+)",
                                    case.findtext("system-out") or ""))
        },
    }
    return status

oracles = json.loads((first / "oracle.json").read_text())
rows = {}
for name, oracle in oracles.items():
    source = first / "inputs" / f"{name}.nl"
    assert len(source.read_bytes()) == oracle["bytes"] and digest(source) == oracle["sha256"]
    case = final / "raw" / name
    original = first / "raw" / name
    status = tuple(int((case / f"{mode}.status").read_text())
                   for mode in ("check", "stdout-c17", "existing", "absent"))
    output = case / "stdout-c17.stdout"
    if oracle["expected_source"] == "selected":
        assert status == (0, 0, 0, 0)
        assert output.read_bytes() == (case / "existing.c").read_bytes()
        assert output.read_bytes() == (case / "absent.c").read_bytes()
        if name.startswith(("helper-direct", "trial14-entry")):
            assert digest(output) == digest(original / "stdout-c17.stdout")
    else:
        expected = (3, 3, 3, 3) if oracle["expected_source"] == "reject" else (0, 4, 4, 4)
        assert status == expected and not output.read_bytes()
        assert (case / "existing.c").read_bytes() == (case / "sentinel").read_bytes()
        assert not (case / "absent.c").exists()
    rows[name] = dict(oracle, status=status, c17_sha256=digest(output))

evidence = {
    "owner": "P6",
    "issue": 2212,
    "base": base,
    "head": head,
    "tree": tree,
    "parents": [base],
    "paths": len((final / "candidate.paths").read_text().splitlines()),
    "diff_bytes": (final / "candidate.diff").stat().st_size,
    "diff_sha256": digest(final / "candidate.diff"),
    "frontend_full": qualified("GCC Release frontend", "normal-full"),
    "address_leak": qualified("Clang Debug ASan/LSan selected", "address"),
    "undefined": qualified("Clang Debug UBSan selected", "undefined"),
    "strict_native": {
        name: {"result": "PASS", "sha256": digest(final / "native" / f"{name}.log")}
        for name in ("gcc-O0", "gcc-O2", "clang-O0", "clang-O2")
    },
    "named_oom": json.loads((final / "named-oom" / "report.json").read_text()),
    "rows": rows,
    "unrun_local": ["LLVM integration", "full sanitizer suites"],
}
(final / "qualification.json").write_text(json.dumps(evidence, indent=2) + "\n")
print(head, tree, base, evidence["diff_bytes"], evidence["diff_sha256"])
print({key: evidence[key]["passed"] for key in ("frontend_full", "address_leak", "undefined")})
