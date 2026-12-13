"""Qualify the final Trial 18 rework pin and retain the phase boundaries."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent.parent
folder = root / "rework/qualified"
held = root / "rework/held"
base = "c102ded59ce67654fa6d78c4762cc347ffa35e15"
old = "07e858745962f1fffd063f0bfd1b76e8e7aa8c6d"


def data(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", root / "source", *args])


head, tree, parent = (folder / "identity.txt").read_text().split()
assert parent == "d7f7f7aa284e671f27b9f955a95494a1cbf6a535"
assert git("show", "-s", "--format=%P", parent).decode().strip() == old
assert (head, tree, parent) == tuple(git("show", "-s", "--format=%H %T %P").decode().split())
assert not git("status", "--porcelain")
assert git("show", "-s", "--format=%P", old).decode().strip() == base
for name, start in (("pr", base), ("rework", old)):
    assert (folder / (name + ".diff")).read_bytes() == git("diff", "--full-index", "--binary", start, head)
assert sha(root / "first/oracle.json") == "580df9e2bc023ffca8605c5019f418bc3c6b06f66f3cc4e6cc5a066190d75fdb"
assert sha(root / "baseline/matrix/results.json") == "e627c7c63568eed726e43e2ae8a6cc55a97d66684d7e8ef43b18120db9af5128"
assert sha(held / "newlangc") == "127201901e482f4133a4258fedb8e915df89eaceadde721b89c84c75f9eabbf3"


def check_rows(path, expected):
    results = data(path / "results.json")
    assert results.keys() == expected.keys(), (path, results.keys(), expected.keys())
    for name, (statuses, diagnostic, observe) in expected.items():
        result = results[name]
        assert [result[key]["status"] for key in ("check", "c17", "named", "fresh")] == statuses, (name, result)
        if observe:
            assert result["owned"]["status"] == 0 and not result["owned"]["stderr"], (name, result["owned"])
        payload = path / name
        if diagnostic:
            for key in ("check", "c17", "named", "fresh"):
                if result[key]["status"]:
                    assert diagnostic in result[key]["stderr"] and not result[key]["bytes"], (name, key, result[key])
            assert (payload / "prior.c").read_bytes() == b"complete prior result\n"
            assert not (payload / "program.c").exists()
        else:
            assert result["c17"]["bytes"]
            assert len(result["native"]) == 4
            for built, ran in result["native"].values():
                assert built["status"] == ran["status"] == 0 and ran["bytes"] == 0 and not ran["stderr"]
            assert (payload / "program.c").read_bytes() == (payload / "prior.c").read_bytes() == (payload / "stdout.stdout").read_bytes()


frozen = data(root / "first/oracle.json")
positives = Counter()
expected = {}
for name, row in frozen.items():
    source = root / "first" / (name + ".nl")
    assert (source.stat().st_size, sha(source)) == (row["bytes"], row["sha256"])
    if row["diagnostic"]:
        expected[name] = ([3] * 4, row["diagnostic"], False)
    else:
        expected[name] = ([0] * 4, None, True)
        positives[row["row"]] += 1
check_rows(folder / "frozen", expected)
assert positives == {"A": 8, "B": 11, "C": 5, "D": 2, "E": 2, "F": 7}
assert len(frozen) - sum(positives.values()) == 5

expected = {}
for source in sorted((root / "rework/first").glob("*.nl")):
    name = source.stem
    diag = {"b-wrong-type": "P3-TYPE-MISMATCH",
            "d-unused-collision": "AVS-DECL-REGISTRATION",
            "d-used-collision": "AVS-DECL-REGISTRATION"}.get(name)
    owned = name in {"b-direct", "b-bound", "b-direct-effects", "d-u16-writer",
                     "compat-scalar-field", "compat-field-scalar", "compat-field"}
    expected[name] = ([3 if diag else 0] * 4, diag, owned)
check_rows(folder / "replays", expected)
compat = root / "rework/compat-initial"
controls = {"compat-field", "compat-scalar"}
mixed = {"compat-field-scalar", "compat-scalar-field"}
check_rows(compat / "main", {name: ([0] * 4, None, False) for name in controls | mixed})
check_rows(compat / "held", {name: ([0] * 4, None, False) if name in controls
                             else ([0, 4, 4, 4], "V1-BACKEND-UNSUPPORTED", False)
                             for name in controls | mixed})
for name in controls:
    p = name + "/program.c"
    assert (compat / "held" / p).read_bytes() == (folder / "replays" / p).read_bytes()
trace = (folder / "native-clang.log").read_text().splitlines()
assert len(trace) == 64 and all(line.endswith(" PASS") for line in trace)
assert not (folder / "format.log").read_bytes()
early = root / "rework/prototype-d7f7f7aa"
assert sha(early / "p1117-effect.nl") == "094e1988816329fb07eb48369fe179f7cd475139bf41823ea3052be81fb18206"
assert [int((early / pin / "stdout.status").read_text()) for pin in ("held", "prototype")] == [4, 0]
assert (early / "prototype/stdout.stdout").stat().st_size == 1494
check_rows(folder / "p1117-fence", {"p1117-effect": ([0, 4, 4, 4], "V1-BACKEND-UNSUPPORTED", False)})

def summary(mode):
    assert (folder / f"{mode}-head.txt").read_text().strip() == head
    suite = ET.parse(folder / f"{mode}.xml").getroot()
    inventory = data(folder / f"{mode}-inventory.json")["tests"]
    tests = suite.findall("testcase")
    assert len(tests) == len(inventory) == int(suite.get("tests"))
    names = [test["name"] for test in inventory]
    assert len(set(names)) == len(names)
    assert Counter(t.get("name") for t in tests) == Counter(names)
    assert all(int(suite.get(key)) == 0 for key in ("disabled", "skipped"))
    failures = {t.get("name"): t.find("failure").get("message")
                for t in tests if t.find("failure") is not None}
    assert len(failures) == int(suite.get("failures"))
    recovered = set()
    retry_digest = {}
    for replay in sorted(folder.glob(f"{mode}-*-retry.xml")):
        retry = ET.parse(replay).getroot()
        assert all(int(retry.get(k)) == 0 for k in ("disabled", "failures", "skipped"))
        retry_tests = retry.findall("testcase")
        assert retry_tests and len(retry_tests) == int(retry.get("tests"))
        for test in retry_tests:
            name = test.get("name")
            assert name in failures and name not in recovered and test.get("status") == "run"
            recovered.add(name)
        retry_digest[replay.name] = sha(replay)
    assert set(failures) == recovered, (mode, failures, recovered)
    assert (folder / f"{'build' if mode == 'normal' else mode}-faults.log").read_text().endswith("PASS\n")
    return {"passed": len(names), "first_failures": failures, "reruns": retry_digest,
            "suite_time_s": suite.get("time"), "junit_sha256": sha(folder / f"{mode}.xml"),
            "inventory_sha256": sha(folder / f"{mode}-inventory.json")}

report = {"head": head, "tree": tree, "parent": parent, "held": old, "base": base,
          "pr_diff": {"paths": len(git("diff", "--name-only", base, head).splitlines()),
                      "bytes": (folder / "pr.diff").stat().st_size, "sha256": sha(folder / "pr.diff")},
          "rework_diff": {"paths": len(git("diff", "--name-only", old, head).splitlines()),
                          "bytes": (folder / "rework.diff").stat().st_size, "sha256": sha(folder / "rework.diff")},
          "frozen_positive": positives, "frozen_negative": 5, "native_runner": len(trace),
          "local": {mode: summary(mode) for mode in ("normal", "address", "undefined")}}
print(json.dumps(report, indent=2))
