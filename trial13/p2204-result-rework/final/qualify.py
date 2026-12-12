import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


root = Path(sys.argv[1])
first = root / "first"
final = root / "final"
head, tree, parent = (final / "identity.txt").read_text().splitlines()
sweeps = ("u8-ok", "usize-err", "direct-result-err", "known-ok")


def digest(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def ctest(mode, count):
    cases = ET.parse(final / f"{mode}.xml").getroot().findall("testcase")
    assert len(cases) == count, (mode, len(cases))
    cases_by_name = {case.attrib["name"]: case for case in cases}
    assert len(cases_by_name) == count
    assert all(case.find("skipped") is None for case in cases)
    failed = {name: case for name, case in cases_by_name.items()
              if case.find("failure") is not None}
    if failed:
        assert mode == "full"
        for case in failed.values():
            assert "FileExistsError:" in case.findtext("system-out")
        recovered = ET.parse(final / "fresh-outputs.xml").getroot().findall("testcase")
        assert len(recovered) == len(failed)
        assert {case.attrib["name"] for case in recovered} == failed.keys()
        assert all(case.find("failure") is None and case.find("skipped") is None
                   for case in recovered)
        cases_by_name.update((case.attrib["name"], case) for case in recovered)
    oom = {}
    for trial in sweeps:
        text = cases_by_name[f"p2204_result_{trial}_oom.unit"].findtext("system-out")
        assert "zero_partial_C=PASS recovery=PASS" in text and "internal=0" in text
        oom[trial] = int(re.search(r"positions=(\d+) ", text)[1])
    return {"passed": count, "oom_positions": oom, "fresh_output_retries": sorted(failed)}


native = {}
for compiler in ("gcc", "clang"):
    for opt in ("O0", "O2"):
        name = f"{compiler}-{opt}"
        text = (final / f"{name}.log").read_text()
        successes = re.findall(r"^(\S+) ([0-9a-f]{64}) tag=(\d) payload=(\d+) continuation=(\d)$", text, re.M)
        rejects = re.findall(r"^(\S+) (\S+) stdout=0 named unchanged .*rollback=PASS artifact=NULL$", text, re.M)
        assert len(successes) == 14 and len(rejects) == 6, (name, len(successes), len(rejects))
        native[name] = {
            "positives": {case: {"source_sha256": sha, "tag": int(tag), "payload": int(v),
                                 "producer_calls": 1, "continuation_calls": int(cont)}
                          for case, sha, tag, v, cont in successes},
            "rejects": dict(rejects),
        }

for case, codes in {"direct-result-err": (3, 3), "direct-result-ok": (3, 3),
                    "known-ok": (0, 4), "known-err": (0, 0)}.items():
    raw = first / "raw" / case
    assert tuple(int((raw / f"{stage}.status").read_text()) for stage in ("check", "c17")) == codes
    if codes[1]:
        assert not (raw / "c17.stdout").stat().st_size and (raw / "destination").read_text().strip() == "same"
    new = final / "exact-raw" / case
    assert all(not int((new / f"{stage}.status").read_text()) for stage in ("check", "c17", "named", "owned"))
    assert (new / "c17.stdout").read_bytes() == (new / "named.c").read_bytes()

array = json.loads((final / "ctest-inventory.json").read_text())["tests"]
assert len(array) == 1494
record = {
    "base": "4b45eaff1ed4c0cb9e8a62074af75e7e5c6322d0",
    "old_draft_head": parent, "head": head, "tree": tree, "parents": [parent],
    "compiler_before": digest(first / "newlangc"),
    "rework_diff": digest(final / "rework.patch") | {"paths": len((final / "rework-paths.txt").read_text().splitlines())},
    "combined_diff": digest(final / "combined.patch") | {"paths": len((final / "combined-paths.txt").read_text().splitlines())},
    "frontend_release": ctest("full", 1494),
    "address_leak": ctest("address", 25),
    "undefined": ctest("undefined", 25),
    "strict_c17_native": native,
}
(final / "qualification.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps({k: v for k, v in record.items() if k != "strict_c17_native"}, indent=2))
