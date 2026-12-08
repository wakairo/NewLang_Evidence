"""Find test-runner literal sibling executables in the configured target graph."""

import ast
import json
from pathlib import Path
import sys


out = Path(sys.argv[1])
source, build_root = map(Path, (out / "after/paths.txt").read_text().splitlines())
functions = json.loads((out / "impact.json").read_text())
selected = set(functions["focused_sanitizer_tests"])
planned = set(functions["focused_sanitizer_build_roots"])
model = out / "after/codemodel"
config = json.loads(next(model.glob("codemodel-v2-*.json")).read_text())["configurations"][0]
targets = {v["name"] for v in config["targets"]}
inventory = json.loads((out / "after/inventory.stdout").read_text())["tests"]
edges = []
for test in inventory:
    if test["name"] not in selected:
        continue
    for script in map(Path, test.get("command", [])):
        if script.suffix != ".py" or not script.is_relative_to(source):
            continue
        for expression in ast.walk(ast.parse(script.read_text())):
            if (isinstance(expression, ast.BinOp) and isinstance(expression.op, ast.Div)
                    and isinstance(expression.right, ast.Constant)
                    and isinstance(expression.right.value, str)
                    and expression.right.value in targets):
                target = expression.right.value
                edges.append({"test": test["name"], "script": str(script.relative_to(source)),
                              "line": expression.lineno, "target": target})
                planned.add(target)

assert any(edge["target"] == "p718_gate_test" for edge in edges)
report = {"literal_runtime_executable_edges": edges,
          "added_roots": sorted(planned.difference(functions["focused_sanitizer_build_roots"])),
          "complete_roots": sorted(planned)}
(out / "runtime-companions.json").write_text(json.dumps(report, indent=2) + "\n")
(out / "focused-targets-complete.txt").write_text("\n".join(sorted(planned)) + "\n")
print(json.dumps(report, indent=2))
