"""measure.py COMPILER SRCDIR OUTDIR [--time]: verdicts, builds and runs; --time adds serial time and peak memory."""
import sys, os, subprocess, resource, json, shutil, time, re
from concurrent.futures import ThreadPoolExecutor
nl, src, out = sys.argv[1:4]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = R + "/harness"; os.makedirs(out + "/w", exist_ok=True); LIMIT = 300
W = R + "/measure/count.c"
def sh(cmd, stdout=None, **k):
    t = time.time()
    p = subprocess.Popen(cmd, stdout=stdout or subprocess.PIPE, stderr=subprocess.PIPE, **k)
    try: o, e = p.communicate(timeout=LIMIT); rc = p.returncode
    except subprocess.TimeoutExpired: p.kill(); o, e = p.communicate(); rc = "timeout"
    return rc, (o or b"").decode(errors="replace"), e.decode(errors="replace"), time.time() - t
def one(f):
    n = f[:-5]; w = f"{out}/w/{n}"; shutil.copy(f"{src}/{f}", w + ".nl"); s = open(w + ".nl").read()
    lib = "export(c)" in s; hdr = ["--c-header", H + "/sink.h"] if "extern(c" in s else []
    r = dict(id=n); rc, o, e, t = sh([nl, "--check"] + hdr + [w + ".nl"]); 
    if rc not in (0, 3) and hdr: rc, o, e, t = sh([nl, "--check", w + ".nl"])
    r.update(check=rc, check_s=round(t, 3)); open(w + ".diag", "w").write(o + e)
    if rc != 0:
        _, o, e, _ = sh([nl, "--check", "--errors=some", w + ".nl"]); open(w + ".all.diag", "w").write(o + e); return r
    if lib: rc, o, e, t = sh([nl, "--emit-c-library", w] + hdr + [w + ".nl"])
    else:
        with open(w + ".c", "wb") as g: rc, o, e, t = sh([nl, w + ".nl"], stdout=g)
    r["emit"] = rc; open(w + ".emit.diag", "w").write(o + e)
    if rc != 0: return r
    good = True; r["runs"] = {}
    m = re.search(r"\d+", next((l.split("|")[2] for l in open(R + "/EXPECT.md") if l.startswith(f"| {n} |")), "")); want = int(m[0]) if m else None
    for cc in ("gcc-14", "clang"):
        for mode, fl in (("plain", ["-O2"]), ("san", ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"])):
            x = f"{w}.{cc}.{mode}"; cs = [w + ".c"] + ([f"{H}/{n}.c"] if lib else []) + ([w + "_extern.c"] if hdr else [])
            fl = fl + ["-std=c17", "-I", H] + ([f'-DPANK_HEADER="{w}.h"'] if lib else [])
            if mode == "plain": cs.append(W); fl += ["-Wl,--wrap=free,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc,--wrap=realloc"]
            rc, o, e, _ = sh([cc] + fl + cs + ["-o", x])
            if rc: r["runs"][f"{cc}/{mode}"] = "build: " + e[:300]; good = False; continue
            rc, o, e, _ = sh([x], env=dict(os.environ, ASAN_OPTIONS="allocator_may_return_null=1:detect_leaks=1"))
            got = re.search(r"COUNT (\d+) (\d+)", e); v = "ok" if rc == 0 else f"rc={rc} " + e[-300:]
            if mode == "plain" and got: 
                r["allocs"], r["frees"] = map(int, got.groups())
                if want is not None and r["frees"] != want: v = f"frees {r['frees']} != {want}"
            r["runs"][f"{cc}/{mode}"] = v; good &= v == "ok"
    r["passed"] = good; return r
def peak(cmd):
    code = "import resource,subprocess,sys,time;t=time.time();p=subprocess.run(sys.argv[1:],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);print(p.returncode,round(time.time()-t,3),resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024)"
    c = subprocess.run([sys.executable, "-I", "-c", code] + cmd, capture_output=True, text=True).stdout.split(); return float(c[1]), int(c[2])
fs = sorted(f for f in os.listdir(src) if f.endswith(".pank"))
with ThreadPoolExecutor(3) as ex: rs = list(ex.map(one, fs))
if "--time" in sys.argv:
    for r in rs:
        w = f"{out}/w/{r['id']}"; r["check_s"], r["check_mb"] = peak([nl, "--check", w + ".nl"])
        if r["check"] == 0:
            hdr = ["--c-header", H + "/sink.h"] if r["id"] == "S34" else []
            r["emit_s"], r["emit_mb"] = peak([nl] + (["--emit-c-library", w + ".t"] + hdr if os.path.exists(w + ".h") else []) + [w + ".nl"])
json.dump(rs, open(out + "/results.json", "w"), ensure_ascii=False, indent=1)
for r in rs: print(r["id"], "check", r["check"], r["check_s"], "emit", r.get("emit"), "passed", r.get("passed"), {k: v for k, v in r.get("runs", {}).items() if v != "ok"} or "", "" if r["check"] == 0 else open(f"{out}/w/{r['id']}.diag").read()[:230].replace("\n", " / "))
