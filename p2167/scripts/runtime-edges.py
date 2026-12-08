"""Summarize file and executable edges observed by the final runtime trace."""

import json
from pathlib import Path
import re
import sys


out = Path(sys.argv[1])
source = (out / "after/paths.txt").read_text().splitlines()[0]
trace = (out / "runtime.files").read_text(errors="replace")
files = set(re.findall(r'"' + re.escape(source) + r'/([^"\\]*)"', trace))
files = sorted(f for f in files if "__pycache__/" not in f and f.startswith("tests/"))
expected = {
    "tests/p2167/run.py", "tests/p2155/source/product-if.nl",
    "tests/p1997/run.py", "tests/p1984/run.py", "tests/p2032/observer.py",
    "tests/p634/history/manifest.json", "tests/p634/history/p605.gitpack",
    "tests/p605/run-current.py", "tests/p603/integration_test.py",
}
assert expected <= set(files), sorted(expected.difference(files))
git_ops = sorted({op for op in ("index-pack", "cat-file", "rev-parse")
                  if any(f'"{op}"' in line for line in trace.splitlines()
                         if "execve(" in line)})
report = {
    "observed_checkout_test_files": files,
    "observed_historical_git_operations": git_ops,
    "configured_direct_executable_edges": json.loads((out / "impact.json").read_text())[
        "direct_executable_ctests"],
    "inferred_runtime_companions": json.loads((out / "runtime-companions.json").read_text()),
}
(out / "runtime-edges.json").write_text(json.dumps(report, indent=2) + "\n")
print(f"{len(files)} observed fixture/runner/history paths, "
      f"{len(git_ops)} historical Git operations")
