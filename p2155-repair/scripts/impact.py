"""Map the pinned diff to real CMake/CTest dependencies before qualification."""
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
build = Path(sys.argv[2]).resolve()
base, head, inventory, output = sys.argv[3:]
output = Path(output)
output.mkdir(exist_ok=True)

def git(*args):
    return subprocess.check_output(("git", "-C", root, *args), text=True)

def relative(value):
    path = Path(value)
    if path.is_absolute() and path.is_relative_to(root):
        return path.relative_to(root).as_posix()
    return value if value in tracked else None

tracked = set(git("ls-files").splitlines())
changed = set(git("diff", "--no-renames", "--name-only", base, head).splitlines())
production = {p for p in changed if p.startswith(("src/", "include/"))}
hunks = git("diff", "--unified=0", base, head, "--", "src", "include")
symbols = sorted(set(re.findall(r"\b(?:nl_[a-z]\w+|copy_call_[a-z]\w+)\b", "\n".join(
    x for x in hunks.splitlines() if x.startswith(("+", "-", "@@"))
))))
include_in = defaultdict(set)
basenames = defaultdict(set)
for path in tracked:
    if path.endswith((".h", ".inc")):
        basenames[Path(path).name].add(path)
for path in tracked:
    if not path.endswith((".c", ".h", ".inc")) or "/history/" in path or "/evidence/" in path:
        continue
    candidate = root / path
    if not candidate.is_file():
        continue
    for header in re.findall(r'^\s*#\s*include\s*"([^"]+)"',
                             candidate.read_text(errors="replace"), re.M):
        local = {str(Path(path).parent / header), "src/" + header, "include/" + header}
        for target in (local & tracked) or basenames.get(Path(header).name, ()):
            include_in[target].add(path)

def closure(seed, edges):
    pending = list(seed)
    found = set(seed)
    while pending:
        for path in edges.get(pending.pop(), ()):
            if path not in found:
                pending.append(path)
                found.add(path)
    return found

include_paths = closure(production, include_in)
replies = build / ".cmake/api/v1/reply"
model = json.loads(next(replies.glob("codemodel-v2-*.json")).read_text())
target_files = model["configurations"][0]["targets"]
targets, artifact_to_target, target_reverse = {}, {}, defaultdict(set)
for item in target_files:
    target = json.loads((replies / item["jsonFile"]).read_text())
    key = target["id"]
    sources = {path for entry in target.get("sources", ()) if (path := relative(entry["path"]))}
    targets[key] = {"name": target["name"], "type": target["type"], "sources": sources}
    for dep in target.get("dependencies", ()):
        target_reverse[dep["id"]].add(key)
    for filename in target.get("artifacts", ()):
        artifact_to_target[Path(filename["path"]).name] = key
linked = closure({key for key, meta in targets.items()
                  if meta["sources"] & include_paths}, target_reverse)

# Chase registered Python runners through literal paths and project test package
# references. Dynamic imports are conservative grounds for the full frontend run.
packages = defaultdict(set)
for path in tracked:
    m = re.fullmatch(r"tests/(p\d+)/(.+?)(?:\.py|\.json|\.nl|\.c|\.h)", path)
    if m and "/evidence/" not in path and "/history/" not in path:
        packages[m[1]].add(path)
text_edges, helper_targets, hash_refs = defaultdict(set), defaultdict(set), {}
names = {targets[k]["name"]: k for k in targets}
for path in sorted(tracked):
    if not path.startswith(("tests/", "scripts/")) or "/evidence/" in path or "/history/" in path:
        continue
    if not path.endswith((".py", ".cmake", ".json")) or not (root / path).is_file():
        continue
    content = (root / path).read_text(errors="replace")
    literals = set(re.findall(r"(?:src|include|tests)/[\w./-]+\.(?:c|h|py|json|nl)", content))
    for package in set(re.findall(r"\bp\d{3,5}\b", content)):
        literals.update(packages.get(package, ()))
    if path.endswith(".py"):
        try:
            tree = ast.parse(content)
        except SyntaxError:
            tree = None
        if tree:
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    name = node.value
                    if name in names:
                        helper_targets[path].add(names[name])
                    if name.endswith((".py", ".json", ".nl")):
                        literals.add((Path(path).parent / name).as_posix())
    text_edges[path].update(literals & tracked)
    if re.search(r"sha256|frozen\.json|checksum", content, re.I):
        hash_refs[path] = sorted(set(re.findall(r"(?:src|include)/[\w./-]+\.(?:c|h)", content)))

inventory = json.loads(Path(inventory).read_text())["tests"]
selected = {}
for row in inventory:
    name, command = row["name"], row.get("command", ())
    roots = {p for arg in command if (p := relative(arg))}
    paths = closure(roots, text_edges)
    ids = {artifact_to_target[Path(arg).name] for arg in command
           if Path(arg).name in artifact_to_target}
    for path in paths:
        ids.update(helper_targets[path])
    hashes = sorted(p for p in paths if p in hash_refs)
    selected[name] = {
        "command": command,
        "tracked_argv": sorted(roots),
        "runner_closure_size": len(paths),
        "impacted_build_targets": sorted(targets[k]["name"] for k in ids & linked),
        "build_targets": sorted(targets[k]["name"] for k in ids),
        "indirect_file_matches": sorted(paths & (include_paths | changed)),
        "historical_readers": hashes,
        "reason": "common semantic and checked BODY changes require full frontend coverage",
    }

report = {
    "base": base, "head": head, "tree": git("rev-parse", head + "^{tree}").strip(),
    "changed": sorted(changed), "production": sorted(production), "changed_symbols": symbols,
    "include_reverse_closure": sorted(include_paths), "linked_targets": sorted(targets[k]["name"] for k in linked),
    "build_policy": "default all target includes runner companions even with dynamic paths",
    "historical_source_readers": hash_refs,
    "frozen_proof_paths": json.loads((root / "tests/p605/frozen.json").read_text())["adopted_proof_files"],
    "selected": selected,
}
(output / "impact.json").write_text(json.dumps(report, indent=2) + "\n")
(output / "selected.txt").write_text("\n".join(selected) + "\n")
print(f"{len(changed)} paths, {len(production)} production, {len(symbols)} symbols, "
      f"{len(include_paths)} reverse includes, {len(linked)} linked targets, "
      f"{len(targets)} total targets, {len(selected)} selected actual CTests")
for name in ("p634_historical_hash.unit", "p605_arithmetic_comparison.integration",
             "p2155_product_result_and_change.integration"):
    item = selected[name]
    print(name, item["build_targets"], "runner/hash paths", item["historical_readers"][:8])
