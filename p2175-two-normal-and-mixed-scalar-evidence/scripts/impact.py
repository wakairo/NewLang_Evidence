"""Record CMake/CTest impact and carry forward the sanitizer denominator."""

import json
import re
import subprocess
import sys
from pathlib import Path


candidate, build, raw, previous, prior_focus = map(Path, sys.argv[1:])
base = "51441b5f079e03ca416241c0f9b9ad171695419b"


def read(path):
    return json.loads(path.read_text())


def git(*args):
    return subprocess.check_output(["git", "-C", candidate, *args], text=True)


reply = build / ".cmake/api/v1/reply"
model = read(next(reply.glob("codemodel-v2-*.json")))["configurations"][0]
target_names = {entry["id"]: entry["name"] for entry in model["targets"]}
targets = {
    entry["name"]: read(reply / entry["jsonFile"]) for entry in model["targets"]
}
paths = set(git("diff", "--name-only", base, "HEAD").splitlines())
affected = {}
for name, config in targets.items():
    files = {entry["path"] for entry in config.get("sources", [])}
    for dep in (build / f"CMakeFiles/{name}.dir").rglob("*.o.d"):
        files.update(re.findall(re.escape(str(candidate)) + r"/([^\s\\]+)", dep.read_text()))
    if relevant := sorted(paths & files):
        affected[name] = relevant

downstream = set(affected)
while True:
    size = len(downstream)
    for name, config in targets.items():
        if any(target_names[entry["id"]] in downstream
               for entry in config.get("dependencies", [])):
            downstream.add(name)
    if size == len(downstream):
        break

artifacts = {
    str(build / entry["path"]): name
    for name, config in targets.items()
    for entry in config.get("artifacts", [])
}
before = {test["name"]: test for test in read(previous)["tests"]}
after = {test["name"]: test for test in read(raw / "release-inventory.json")["tests"]}
assert len(before) == 1481 and len(after) == 1483
assert not before.keys() - after.keys()
assert after.keys() - before.keys() == {
    "p2175_two_normal_scalar_rollback.unit", "p2175_mixed_local_scalar_rollback.unit"
}
selected = sorted(
    set(prior_focus.read_text().splitlines())
    | {name for name in after
       if re.match(r"^p(?:718|722|728|930|1158|2106|2109|2112|2175)_", name)}
    | {"p990_negative_sources.integration", "p990_new_native.integration",
       "p990_p986_native.integration"}
)
assert set(selected) <= after.keys()
native_runner = candidate / "tests/p990/run.py"
indirect = {}
for path in re.findall(r'root\.parent / "([^"]+\.py)"', native_runner.read_text()):
    driver = candidate / "tests" / path
    for target in re.findall(r'cli\.parent / "([a-zA-Z0-9_]+)"', driver.read_text()):
        indirect[target] = driver.relative_to(candidate).as_posix()
assert set(indirect) <= targets.keys()
roots = sorted(
    {artifacts[arg] for name in selected for arg in after[name]["command"]
     if arg in artifacts}
    | {"p718_gate_test"}
    | indirect.keys()
)
direct_tests = sorted(
    name for name, test in after.items()
    if any(artifacts.get(arg) in downstream for arg in test["command"])
)
status = {
    "base": base,
    "head": git("rev-parse", "HEAD").strip(),
    "paths": sorted(paths),
    "registrations_before": len(before),
    "registrations_after": len(after),
    "new_tests": sorted(after.keys() - before.keys()),
    "direct_affected_targets": affected,
    "transitive_affected_targets": sorted(downstream),
    "tests_using_those_targets": direct_tests,
    "sanitizer_tests": selected,
    "sanitizer_build_roots": roots,
    "sanitizer_indirect_build_roots": indirect,
    "normal_selection": "whole registry",
}
for name, rows in (("sanitizer-tests", selected), ("sanitizer-targets", roots)):
    (raw / f"{name}.txt").write_text("\n".join(rows) + "\n")
(raw / "impact.json").write_text(json.dumps(status, indent=2, sort_keys=True) + "\n")
print(f"{len(paths)} paths, {len(affected)} direct build targets, "
      f"{len(downstream)} transitive build targets, "
      f"{len(direct_tests)} CTests with affected executable arguments, "
      f"all {len(after)} normal and {len(selected)} selected sanitizer CTests")
