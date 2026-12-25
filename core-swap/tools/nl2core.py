#!/usr/bin/env python3
"""Compile a .nl core and turn the C17 it emits into a file that C can include.

usage: nl2core.py NEWLANGC SOURCE.nl OUTPUT.c

Only `main` (which exists to make the core reachable) and the C `main` are
dropped, and names are aligned: nl_fn_N becomes the source name, and other nl_* names get a prefix so two cores can share one file.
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
# The compiler numbers functions by the byte order of their names. Check that
# the C entry calls the number this gives for the Pank main.
order = sorted(names, key=str.encode)
base = min(ids, default=0)
number = {n: base + k for k, n in enumerate(order)}
entry = int(re.search(r"int main\(void\)\n\{\n    nl_fn_(\d+)\(\);", c).group(1))
if sorted(ids) != sorted(number.values()) or number["main"] != entry:
    sys.exit(f"functions do not match: {names} / {ids}")
prefix = "pk_" + Path(out).stem.replace("-", "_") + "_"
# Drop the C entry and the Pank main.
c = c[: c.index("\nint main(void)")] + "\n"
main_id = entry
c = re.sub(rf"^static void nl_fn_{main_id}\(void\);\n", "", c, flags=re.M)
c = re.sub(rf"^static void nl_fn_{main_id}\(void\)\n\{{\n.*?^\}}\n", "", c, flags=re.M | re.S)
for n, i in number.items():
    c = re.sub(rf"\bnl_fn_{i}\b", "pank_" + n, c)
c = re.sub(r"\bnl_(?=(?:type|read_span|write_span)_)", prefix, c)
Path(out).write_text(c)
