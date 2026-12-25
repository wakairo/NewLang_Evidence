import json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path("/home/user/r12"); O = R / "orig"; NL = str(R / "build-cand/newlangc"); OUT = R / "candrun"
OUT.mkdir()
STRICT = "gcc-14 -std=c17 -Wall -Wextra -Wpedantic -Werror".split()
CFG = {"O0": ["-O0"], "O2": ["-O2"], "O3": ["-O3"], "san": "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all".split()}
def run(cmd, log):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    log.write_bytes(("$ %s\nrc=%d\n" % (" ".join(map(str, cmd)), p.returncode)).encode() + p.stdout + p.stderr)
    return p.returncode
def one(job):
    var, src0 = job; k = src0.stem; d = OUT / var / k; d.mkdir(parents=True)
    text = src0.read_text(); hasmain = "fn main()" in text
    if var == "plusmain":
        if hasmain: return None
        text += "\nfn main() -> unit { unit }\n"
    src = d / src0.name; src.write_text(text); r = {}
    for con in ("check", "assume"):
        flag = ["--contracts=" + con]; e = d / con; e.mkdir()
        r[con] = c = {"CHECK": run([NL, *flag, "--check", str(src)], e / "check.log")}
        if c["CHECK"]: continue
        if "export(c)" in text:
            c["emit"] = run([NL, *flag, "--emit-c-library", str(e / "lib"), str(src)], e / "emit.log")
            drv = src0.with_suffix(".c")
            if c["emit"]: continue
            if not drv.exists():
                c["objcc"] = run(STRICT + ["-c", str(e / "lib.c"), "-o", str(e / "lib.o")], e / "obj.log"); continue
            inp = [str(drv), str(e / "lib.c"), "-I", str(O / "tools"), "-I", str(e), '-DENTRY_HEADER="lib.h"']
        elif hasmain or var == "plusmain":
            c["emit"] = run([NL, *flag, "--emit-c17-to", str(e / "out.c"), str(src)], e / "emit.log")
            if c["emit"]: continue
            inp = [str(e / "out.c")]
        else: continue
        for n, f in CFG.items():
            c[n + ".cc"] = run(STRICT + f + inp + ["-o", str(e / n)], e / (n + ".cc.log"))
            if c[n + ".cc"] == 0: c[n] = run([str(e / n)], e / (n + ".log"))
    return var, k, r
jobs = [(v, p) for v in ("asis", "plusmain") for g in "ABC" for p in sorted((O / g).glob("*.nl"))]
with ThreadPoolExecutor(4) as ex: res = [x for x in ex.map(one, jobs) if x]
(OUT / "result.json").write_text(json.dumps(res, indent=1))
for v, k, r in res:
    a, b = r["check"], r["assume"]
    print(v, k, a if a == b else (a, b))
