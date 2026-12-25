#!/usr/bin/env python3
"""Measure the frozen originals. usage: run.py NEWLANGC OUTDIR GROUPS [ENTRY_EMIT]
ENTRY_EMIT: command template for export units, with {cc_out} {hdr_out} {src} {newlangc}."""
import json, pathlib, shlex, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
newlangc, out, groups = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
emit = sys.argv[4] if len(sys.argv) > 4 else None
out.mkdir(parents=True, exist_ok=False)
STRICT = ["gcc-14", "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
CONFIGS = {"O0": ["-O0"], "O2": ["-O2"], "O3": ["-O3"],
           "san": ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]}
def run(cmd, log, stdout=None):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    if stdout: stdout.write_bytes(p.stdout)
    log.write_bytes(b"$ " + shlex.join(map(str, cmd)).encode() + b"\nrc=%d\n" % p.returncode
                    + (b"" if stdout else p.stdout) + p.stderr)
    return p.returncode
rows = {}
for src in sorted(p for g in groups for p in (root / g).glob("*.nl")):
    k = src.stem; d = out / k; d.mkdir(); r = rows[k] = {}
    r["check"] = run([newlangc, "--check", str(src)], d / "check.log")
    if r["check"] != 0: continue
    export = "export(c)" in src.read_text(); has_main = "fn main()" in src.read_text()
    gen = d / "gen.c"
    if export:
        if not emit: r["c17"] = "no-entry-command"; continue
        hdr = d / "entry.h"
        r["c17"] = run([a.format(cc_out=gen, hdr_out=hdr, src=src, newlangc=newlangc) for a in shlex.split(emit)], d / "emit.log")
        driver = src.with_suffix(".c")
        if r["c17"] != 0 or not driver.exists(): continue
        inputs = [str(driver), str(gen), "-I", str(root / "tools"), "-I", str(d), '-DENTRY_HEADER="entry.h"']
    else:
        if not has_main: r["c17"] = "no-main"; continue
        r["c17"] = run([newlangc, str(src)], d / "emit.log", gen)
        if r["c17"] != 0: continue
        inputs = [str(gen)]
    for name, flags in CONFIGS.items():
        exe = d / name
        r[name + ".cc"] = run(STRICT + flags + inputs + ["-o", str(exe)], d / (name + ".cc.log"))
        if r[name + ".cc"] == 0: r[name + ".run"] = run([str(exe)], d / (name + ".run.log"))
(out / "result.json").write_text(json.dumps(rows, indent=1) + "\n")
for k, r in rows.items(): print(k, *("%s=%s" % x for x in r.items()))
