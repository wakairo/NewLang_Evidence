"""Resolve final Git changes against generated compile and CTest graphs."""

from pathlib import Path
import json
import re
import subprocess
import sys


root, build, output = map(Path, sys.argv[1:4])
base, head = sys.argv[4:6]


def git(*args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True)


def load(path):
    return json.loads(path.read_text())


def configured(side):
    directory = output / side
    source, build_root = (directory / "paths.txt").read_text().splitlines()
    model = directory / "codemodel"
    config = load(next(model.glob("codemodel-v2-*.json")))["configurations"][0]
    ids = {target["id"]: target["name"] for target in config["targets"]}
    targets = {}
    for target in config["targets"]:
        data = load(model / target["jsonFile"])
        targets[data["name"]] = {
            "sources": [s["path"] for s in data.get("sources", [])],
            "requires": sorted(ids[d["id"]] for d in data.get("dependencies", [])),
            "artifacts": [a["path"] for a in data.get("artifacts", [])],
            "type": data["type"],
        }

    def norm(value, build_root=build_root, source=source):
        if isinstance(value, str):
            return value.replace(build_root, "{build}").replace(source, "{source}")
        if isinstance(value, list):
            return [norm(v) for v in value]
        return value

    tests = {}
    for test in load(directory / "inventory.stdout")["tests"]:
        tests[test["name"]] = {
            "command": norm(test.get("command", [])),
            "properties": {p["name"]: norm(p["value"]) for p in test["properties"]},
        }
    return targets, tests


before_targets, before_tests = configured("before")
after_targets, after_tests = configured("after")
paths = set(git("diff", "--name-only", "-z", base, head).stdout.decode().rstrip("\0").split("\0"))
functions = git("diff", "--function-context", base, head, "--", "src").stdout.decode()
symbols = sorted(set(re.findall(r"(?m)^@@[^\n]*?@@.*?\b(\w+)\(", functions)))
consumed = {}
for dependency in build.glob("CMakeFiles/*.dir/**/*.o.d"):
    name = dependency.relative_to(build).parts[1].removesuffix(".dir")
    files = set(re.findall(re.escape(str(root)) + r"/([^\s\\]+)", dependency.read_text()))
    changed = sorted(paths.intersection(files))
    if changed:
        consumed.setdefault(name, set()).update(changed)
for target, row in after_targets.items():
    changed = paths.intersection(row["sources"])
    if changed:
        consumed.setdefault(target, set()).update(changed)

affected = set(consumed)
while True:
    more = {name for name, row in after_targets.items()
            if any(item in affected for item in row["requires"])}
    if more <= affected:
        break
    affected.update(more)

artifacts = {f"{{build}}/{path}": name for name, row in after_targets.items()
             for path in row["artifacts"]}
executable_edges = {name: sorted({artifacts[arg] for arg in row["command"] if arg in artifacts})
                    for name, row in after_tests.items()}
direct_tests = sorted(name for name, value in executable_edges.items()
                      if any(target in affected for target in value))

def references(pin, needles):
    opts = [entry for needle in sorted(needles) for entry in ("-e", needle)]
    result = git("grep", "-l", "-F", *opts, pin, "--", "CMakeLists.txt", "cmake",
                 ".github", "tests")
    assert result.returncode in (0, 1), result.stderr.decode()
    return result.stdout.decode().splitlines()


needles = paths | {Path(path).name for path in paths if path.startswith("src/")}
needles |= {"p2155/run.py", "p2167/run.py", "p2167/source", "p2175/run.py",
            "r-trial8-check-if", "p1997/run.py", "p1984/run.py", "p2032/observer.py",
            "p713/native.py", "p1152/run.py", "p1092/p1079_forward.py", "p634/history/manifest.json", "p634/history/p605.gitpack", "p605/run-current.py"}
added = sorted(after_tests.keys() - before_tests.keys())
changed_tests = sorted(n for n in (after_tests.keys() & before_tests.keys())
                       if after_tests[n] != before_tests[n])
assert not set(before_tests).difference(after_tests)
assert len(added) == 2 and all(name.startswith("p2175_") for name in added), added
assert set(changed_tests) == {"p1152_native.integration",
                              *(f"p1079_field_if_{i}.integration" for i in range(3))}, changed_tests
assert {"newlang_semantic", "newlangc", "p2175_owned"} <= set(consumed), consumed.keys()
selected = sorted(after_tests)
focus = [n for n in selected
         if re.match(r"^p(?:13|14|605|634|713|718|1079|1152|2095|2103|2119|2127|2143|2146|2150|2155|2167|2175)_", n)]
focus_targets = sorted({target for name in focus for target in executable_edges[name]}
                       | {"p718_gate_test"})
result = {
    "base": base,
    "head": head,
    "paths": sorted(paths),
    "diff_context_symbols": symbols,
    "registry_before": len(before_tests),
    "registry_after": len(after_tests),
    "new_ctests": added,
    "changed_existing_registrations": changed_tests,
    "target_count": len(after_targets),
    "new_build_targets": sorted(after_targets.keys() - before_targets.keys()),
    "direct_changed_source_or_header_targets": {n: sorted(value) for n, value in consumed.items()},
    "transitive_targets": sorted(affected),
    "direct_executable_ctests": direct_tests,
    "executable_edges": executable_edges,
    "runtime_and_history_references": {pin: references(pin, needles) for pin in (base, head)},
    "selection": "All generated tests, including frontend and the SDK smoke. Shared CHECK changes and dynamic runners.",
    "focused_sanitizer_tests": focus,
    "focused_sanitizer_build_roots": focus_targets,
}
(output / "impact.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
for fname, data in (("selected", selected), ("focused", focus), ("focused-targets", focus_targets)):
    (output / f"{fname}.txt").write_text("\n".join(data) + "\n")
print(f"{len(paths)} paths; {len(before_tests)} → {len(selected)} CTests; "
      f"{len(direct_tests)} use an affected executable directly; "
      f"{len(focus)} sanitizer companions ({len(focus_targets)} build roots)")
