"""Record the affected CMake graph and the actual CTest registries."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path.cwd()
stage = Path(sys.argv[1]).resolve()
release = stage / "release-qualified"
api = release / ".cmake/api/v1/reply"
base = "ec18dc28ae091e325b02a24bcb035508ba17b39f"


def read(path):
    return json.loads(path.read_text())


def git(*args):
    return subprocess.check_output(["git", *args], cwd=root)


index = read(sorted(api.glob("index-*.json"))[-1])
model = read(api / index["reply"]["codemodel-v2"]["jsonFile"])["configurations"][0]
names = {row["id"]: row["name"] for row in model["targets"]}
targets = {row["name"]: read(api / row["jsonFile"]) for row in model["targets"]}
changed = set(git("diff", "--name-only", base, "HEAD").decode().splitlines())
affected = {}
reference = re.compile(re.escape(str(root)) + r"/([^\s\\]+)")
for name, config in targets.items():
    files = {o["path"] for o in config.get("sources", [])}
    for dep in (release / "CMakeFiles" / (name + ".dir")).rglob("*.o.d"):
        files.update(reference.findall(dep.read_text()))
    matched = sorted(changed & files)
    if matched:
        affected[name] = matched

downstream = set(affected)
while True:
    size = len(downstream)
    downstream.update(name for name,t in targets.items()
                      if any(names[row["id"]] in downstream
                             for row in t.get("dependencies", [])))
    if size == len(downstream):
        break

executables = {str(release / a["path"]): name
               for name,t in targets.items() for a in t.get("artifacts", [])}
tests = read(stage / "release-qualified-inventory.json")["tests"]
affected_names = {}
for test in tests:
    matches = []
    for arg in test["command"]:
        if executables.get(arg) in downstream:
            matches.append(executables[arg])
        if arg.startswith(str(root)+"/"):
            relevant = Path(arg).relative_to(root).as_posix()
            if relevant in changed:
                matches.append(relevant)
    if matches:
        affected_names[test["name"]] = sorted(set(matches))

affected_deps = sorted(p for p in changed if p.startswith("tests/") and p.endswith(".py"))
sha = hashlib.sha256(git("diff","--binary","--full-index",base,"HEAD")).hexdigest()
os_data = {"base": base, "head": git("rev-parse","HEAD").decode().strip(), "changed": sorted(changed),
     "diff_sha256": sha, "affected_targets": affected, "transitive_targets": sorted(downstream),
     "all_tests": len(tests), "direct_command_tests": affected_names,
     "runner_paths_for_indirect_review": affected_deps,
     "validation_policy": "full Release registers all tests including indirectly loaded Python drivers",
     "t991_external_sidecar": ["t991_contract_accept.integration","t991_contract_reject.integration"]}
(stage/"qualification-impact.json").write_text(json.dumps(os_data, indent=2, sort_keys=True)+"\n")
print(f"changes={len(changed)} direct_targets={len(affected)} all_targets={len(downstream)} direct_command_tests={len(affected_names)} registry={len(tests)} sha={sha}")
