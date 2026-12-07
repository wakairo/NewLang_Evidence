"""Measure both generated CTest registries and the changed runners' file edges."""
import json
from pathlib import Path
import re
import subprocess
import sys


root, build = map(Path, sys.argv[1:3])
base, head = sys.argv[3:5]
out = Path(sys.argv[5])
direct = ("p634_historical_hash.unit", "p605_arithmetic_comparison.integration",
          "p605_mutant_phase.unit")


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def git(*args):
    return subprocess.check_output(["git", "-C", root, *args])


def records(side):
    directory = out / side
    inventory = read(directory / "inventory.stdout")["tests"]
    tests = {}
    for row in inventory:
        assert row.get("command"), row["name"]
        tests[row["name"]] = {
            "command": row["command"],
            "properties": {item["name"]: item["value"] for item in row["properties"]},
        }
    cmake = directory / "codemodel"
    config = read(next(cmake.glob("codemodel-v2-*.json")))["configurations"][0]
    ids = {target["id"]: target["name"] for target in config["targets"]}
    targets = {}
    artifacts = {}
    for item in config["targets"]:
        target = read(cmake / item["jsonFile"])
        name = target["name"]
        targets[name] = {
            "type": target["type"],
            "sources": sorted(value["path"] for value in target.get("sources", [])),
            "dependencies": sorted(ids[d["id"]] for d in target.get("dependencies", [])),
            "cmake_files": sorted(target["backtraceGraph"]["files"]),
        }
        for artifact in target.get("artifacts", []):
            artifacts[str(build / artifact["path"])] = name
    return tests, targets, artifacts


def diff_paths():
    columns = git("diff", "--name-status", "-z", "-M", base, head).decode().split("\0")
    rows = []
    cursor = 0
    while columns[cursor]:
        status = columns[cursor]
        width = 2 if status.startswith(("R", "C")) else 1
        rows.append((status, columns[cursor + 1:cursor + 1 + width]))
        cursor += 1 + width
    return rows


def file_edges(side, name):
    text = (out / side / f"{name}.files").read_text(errors="replace")
    source = re.escape(str(root) + "/")
    tree_paths = sorted(set(re.findall(r'"' + source + r'([^"\\]*)"', text)))
    tree_paths = [p for p in tree_paths if "__pycache__/" not in p]
    fixture_paths = set(re.findall(
        r'/(?:p634-fixed|p1098-historical|p634-hash)-[^/"]+/((?:src|include|tests)/[^"]+)"',
        text,
    ))
    git_commands = [line for line in text.splitlines() if 'execve(' in line and
                    any(word in line for word in ('"cat-file"', '"rev-parse"', '"index-pack"'))]
    return {"checkout_reads": tree_paths, "fixture_paths": sorted(fixture_paths),
            "git_path_reads": git_commands}


def recorded_rows(side, name):
    rows = []
    for line in (out / side / f"{name}.stdout").read_text().splitlines():
        match = re.match(r"^\d+: (\{.*\})$", line)
        if match:
            rows.append(json.loads(match.group(1)))
    return rows


def current_cases(side):
    cases = {}
    for row in recorded_rows(side, direct[1]):
        if "source" not in row:
            continue
        if "diagnostic" in row:
            row["diagnostic"] = row["diagnostic"].split("/" + row["source"] + ":", 1)[-1]
        cases[row["source"]] = row
    return cases


before, targets_before, artifacts_before = records("before")
after, targets_after, artifacts_after = records("after")
path_rows = diff_paths()
changed_paths = sorted({path for _, paths in path_rows for path in paths})
assert set(before) == set(after)
changed_commands = [
    name for name in before if before[name]["command"] != after[name]["command"]
]
assert set(changed_commands) == set(direct[:2])
assert all(before[name]["properties"] == after[name]["properties"] for name in before)
assert targets_before == targets_after and artifacts_before == artifacts_after
assert set(changed_paths) == {"CMakeLists.txt", "tests/p605/run-current.py",
                              "tests/p634/history/README.md", "tests/p634/history/manifest.json",
                              "tests/p634/history/p605.gitpack", "tests/p634/history/verify.py"}

trace = {side: {name: file_edges(side, name) for name in direct}
         for side in ("before", "after")}
for name in direct[:2]:
    assert any(p.startswith(("src/", "include/"))
               for p in trace["before"][name]["checkout_reads"])
    assert not any(p.startswith(("src/", "include/"))
                   for p in trace["after"][name]["checkout_reads"])
assert "tests/p603/integration_test.py" in trace["after"][direct[1]]["checkout_reads"]
assert "tests/p603/integration_test.py" not in trace["after"][direct[0]]["checkout_reads"]
assert "tests/p634/history/manifest.json" in trace["after"][direct[0]]["checkout_reads"]
assert "tests/p634/history/p605.gitpack" in trace["after"][direct[0]]["checkout_reads"]
proofs = {
    side: next(row for row in recorded_rows(side, direct[0]) if row.get("genuine") == "PASS")
    for side in ("before", "after")
}
assert proofs["before"] == proofs["after"]
cases = {side: current_cases(side) for side in ("before", "after")}
assert cases["before"] == cases["after"] and len(cases["after"]) == 6

# Match the in-scope historical and current paths to other declared runtime
# references. Arbitrary dynamic test runner paths remain covered by the full run.
needles = changed_paths + [
    "tests/p1098/historical_forward.py", "tests/p634/hash_gate_test.py",
    "tests/p605/integration_test.py", "tests/p605/frozen.json",
    "tests/p1492/history/usize_addition-p605.c", "tests/p603/integration_test.py",
    "tests/p605/composition-frozen.json", "tests/p605/mixed-frozen.json",
]
references = {}
for side, pin in (("before", base), ("after", head)):
    argv = [arg for path in needles for arg in ("-e", path)]
    references[side] = git("grep", "-l", "-F", *argv, pin, "--",
                           "CMakeLists.txt", "tests/**/*.py", "tests/**/*.json",
                           "tests/**/CMakeLists.txt", "cmake/*.cmake").decode().splitlines()

focused = sorted(name for name in after if name in direct or
                 re.match(r"^p(?:603|633|634|1098|1492|2127)_", name))
focused_targets = sorted({artifacts_after[arg] for name in focused
                          for arg in after[name]["command"] if arg in artifacts_after})
write(out / "impact.json", {
    "base": base,
    "head": head,
    "diff": path_rows,
    "registry_before": len(before),
    "registry_after": len(after),
    "changed_commands": {name: {"before": before[name], "after": after[name]}
                         for name in changed_commands},
    "target_count": len(targets_after),
    "compiled_target_graph_changed": False,
    "guard_targets": {name: targets_after[name] for name in focused_targets},
    "fixed_scope_regressions": focused,
    "references": references,
    "runtime_trace": trace,
    "historic_gate": proofs,
    "current_cases": cases,
    "selection": "All frontend CTests because the root CMake registration and "
                 "legacy dynamic file copies affect indirect test resolution.",
})
(out / "selected.txt").write_text("\n".join(after) + "\n")
(out / "focused.txt").write_text("\n".join(focused) + "\n")
(out / "focused-targets.txt").write_text("\n".join(focused_targets) + "\n")
print(f"{len(changed_paths)} paths, {len(after)} CTests before/after, "
      f"{len(targets_after)} unchanged build targets, {len(changed_commands)} command changes")
print(f"{len(focused)} guard tests, {len(focused_targets)} transitive-build roots")
print(f"Legacy negative controls: {len(proofs['after']['rejected'])} preserved. "
      "All six P605 current results match the original runner.")

