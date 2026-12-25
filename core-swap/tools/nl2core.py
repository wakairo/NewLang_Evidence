#!/usr/bin/env python3
"""Compile a .nl core and turn the C17 it emits into a file that C can include.

usage: nl2core.py NEWLANGC SOURCE.nl OUTPUT.c

Only `main` (which exists to make the core reachable) and the C `main` are
dropped, and names are aligned: nl_fn_N becomes the source name of the N-th
function, and other nl_* names get a prefix so two cores can share one file.
Bodies are not edited.
"""
import re, subprocess, sys
from pathlib import Path

newlangc, src, out = sys.argv[1:4]
text = Path(src).read_text()
run = subprocess.run([newlangc, src], capture_output=True, text=True)
if run.returncode:
    sys.exit(run.stderr.strip())
c = run.stdout
names = re.findall(r"^fn\s+(\w+)", text, re.M)
ids = [int(n) for n in re.findall(r"^static [^;{]*?\bnl_fn_(\d+)\([^;{}\n]*\);$", c, re.M)]
if len(ids) != len(names) or ids != sorted(ids) or names[-1] != "main":
    sys.exit(f"functions do not match: {names} / {ids}")
prefix = "pk_" + Path(out).stem.replace("-", "_") + "_"
# Drop the C entry and the Pank main.
c = c[: c.index("\nint main(void)")] + "\n"
main_id = ids[-1]
c = re.sub(rf"^static void nl_fn_{main_id}\(void\);\n", "", c, flags=re.M)
c = c[: c.index(f"static void nl_fn_{main_id}(void)")]
for n, i in zip(names, ids):
    c = re.sub(rf"\bnl_fn_{i}\b", "pank_" + n, c)
c = re.sub(r"\bnl_(?=(?:type|read_span|write_span)_)", prefix, c)
Path(out).write_text(c)
