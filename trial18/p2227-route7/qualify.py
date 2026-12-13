from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
final = root / "final"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", root / "source", *args])


head, tree, base = git("show", "-s", "--format=%H %T %P").decode().split()
assert base == "c102ded59ce67654fa6d78c4762cc347ffa35e15"
assert not git("status", "--porcelain")
assert (head, tree, base) == tuple((final / "identity.txt").read_text().split())
diff = (final / "candidate.diff").read_bytes()
assert diff == git("diff", "--binary", "--full-index", base, head)
assert digest(root / "first/oracle.json") == "580df9e2bc023ffca8605c5019f418bc3c6b06f66f3cc4e6cc5a066190d75fdb"
assert digest(root / "baseline/matrix/results.json") == "e627c7c63568eed726e43e2ae8a6cc55a97d66684d7e8ef43b18120db9af5128"
oracles = json.loads((root / "first/oracle.json").read_text())
report = {}
for variant in ["baseline", "final"]:
    folder = root / variant / "matrix"
    rows = json.loads((folder / "results.json").read_text())
    results = {}
    for name, oracle in oracles.items():
        src = root / "first" / (name + ".nl")
        assert (src.stat().st_size, digest(src)) == (oracle["bytes"], oracle["sha256"])
        row = rows[name]
        codes = [row[k]["status"] for k in ["check", "c17", "named", "fresh"]]
        diagnostic = oracle["diagnostic"]
        if diagnostic:
            assert codes == [3]*4 and all(diagnostic in row[k]["stderr"] and not row[k]["bytes"]
                                           for k in ("check", "c17", "named", "fresh"))
        elif variant == "final":
            assert codes == [0]*4 and row["owned"]["status"] == 0, (name, row)
        if not codes[1]:
            assert all(build["status"] == native["status"] == 0 and not native["bytes"]
                       and not native["stderr"] for build, native in row["native"].values())
            assert (folder/name/"program.c").read_bytes() == (folder/name/"prior.c").read_bytes()
        else:
            assert not (folder/name/"program.c").exists() and not row["c17"]["bytes"]
            assert (folder/name/"prior.c").read_bytes() == b"complete prior result\n"
        results[name] = dict(row=oracle["row"], check=codes[0], c17=codes[1],
                             owned=row["owned"]["status"] if row["owned"] else None)
    report[variant] = results
for phase in ("normal", "address", "undefined"):
    assert (final / (phase + "-head.txt")).read_text().strip() == head
    suite = ET.parse(final / (phase + ".xml")).getroot()
    inventory = json.loads((final / (phase + "-inventory.json")).read_text())
    reported = suite.findall("testcase")
    names = [entry["name"] for entry in inventory["tests"]]
    assert len(names) == len(set(names)) == len(reported) == int(suite.get("tests"))
    assert Counter(n.get("name") for n in reported) == Counter(names)
    assert all(int(suite.get(k)) == 0 for k in ("disabled", "skipped"))
    failed = {n.get("name"): n.find("failure").get("message")
              for n in reported if n.find("failure") is not None}
    assert len(failed) == int(suite.get("failures"))
    assert all(n.get("status") == ("fail" if n.get("name") in failed else "run")
               for n in reported)
    recovered, receipts = set(), {}
    for replay in sorted(final.glob(phase + "-*-retry.xml")):
        check = ET.parse(replay).getroot()
        assert all(int(check.get(k)) == 0 for k in ("disabled", "failures", "skipped"))
        tests = check.findall("testcase")
        assert tests and len(tests) == int(check.get("tests"))
        for test in tests:
            name = test.get("name")
            assert test.get("status") == "run" and test.find("failure") is None
            assert name in failed and name not in recovered
            recovered.add(name)
        receipts[replay.name] = digest(replay)
    assert recovered == set(failed), (phase, failed, recovered)
    report[phase] = {"count": len(names), "first_time_s": suite.get("time"),
                     "first_failures": failed, "retry_junit_sha256": receipts,
                     "inventory_sha256": digest(final / (phase + "-inventory.json")),
                     "junit_sha256": digest(final / (phase + ".xml"))}
for mode in ("build", "address", "undefined"):
    assert (final / (mode + "-faults.log")).read_text().endswith("PASS\n"), mode
assert sum(line.endswith("PASS") for line in (final/"native-clang.log").read_text().splitlines()) == 55
print(json.dumps(dict(issue=2227, trial=18, head=head, tree=tree, base=base,
                      diff_bytes=len(diff), diff_sha256=hashlib.sha256(diff).hexdigest(),
                      results=report), indent=2))
