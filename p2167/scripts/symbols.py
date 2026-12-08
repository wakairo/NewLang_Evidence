"""Map zero-context Git diff line ranges to definitions in the two pinned texts."""

import json
from pathlib import Path
import re
import subprocess
import sys


repo, base, head, out = sys.argv[1:]


def git(*args):
    return subprocess.check_output(["git", "-C", repo, *args], text=True)


def functions(text):
    # These C sources use a file-scope opening and closing brace on its own
    # line for function bodies. Exclude declarations and aggregate definitions.
    pattern = re.compile(
        r"^([A-Za-z_][^;{}#]*?\b([A-Za-z_]\w*)\([^;{}]*?\))\s*\n\{.*?^\}",
        re.M | re.S,
    )
    return [(text.count("\n", 0, m.start()) + 1,
             text.count("\n", 0, m.end()) + 1, m[2]) for m in pattern.finditer(text)]


paths = git("diff", "--name-only", base, head, "--", "src").splitlines()
report = {}
for path in paths:
    patch = git("diff", "--unified=0", base, head, "--", path)
    hunks = re.findall(r"(?m)^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", patch)
    for side, pin, offset in (("base", base, 0), ("head", head, 2)):
        definitions = functions(git("show", f"{pin}:{path}"))
        names = set()
        unassigned = []
        for hunk in hunks:
            start, count = int(hunk[offset]), int(hunk[offset + 1] or 1)
            if not count:
                continue
            touched = {n for lo, hi, n in definitions if lo <= start + count - 1 and hi >= start}
            if not touched:
                unassigned.append([start, count])
            names.update(touched)
        report.setdefault(path, {})[side] = {
            "definitions": sorted(names),
            "other_diff_ranges": unassigned,
        }
Path(out).write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({path: row["head"]["definitions"] for path, row in report.items()}))
