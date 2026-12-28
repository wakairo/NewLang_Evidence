"""python3 gate20.py FILE CHANGE [--hidden]：組み立てと試験。FILE と同じ場所の run.h を使う"""
import pathlib, random, struct, subprocess, sys, tempfile, shutil, os
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import model20 as m
SAME = pathlib.Path("/home/user/ev-lutf40/v2568/same")
W = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free"
def sh(c, t):
    p = subprocess.run(c, shell=True, cwd=t, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300); return p.returncode, p.stdout.decode(errors="replace")
def main(f, k, hidden):
    r = random.Random(3); cs = []
    for d in (m.hidden(k) if hidden else m.public(k)):
        for lim in ((None, 0, 7, 1 << 40) if k == 8 else (None,)):
            if k == 8 and lim is None and not hidden: continue
            code, want = m.run(k, d, 1 << 40, lim); cap = len(m.run(k, d, 1 << 40)[1]) if m.run(k, d, 1 << 40)[0] != 2 else 200000
            cs.append((d, cap, 0, *m.run(k, d, cap, lim), lim))
            if cap and r.random() < .5: q = r.choice((cap - 1, r.randrange(cap))); cs.append((d, q, 0, *m.run(k, d, q, lim), lim))
            if r.random() < .3: cs += [(d, cap, j, *m.run(k, d, cap, lim), lim) for j in (1, 2)]
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); shutil.copy(f.parent / "run.h", t); D = (SAME / "drive.c").read_text()
        if k == 8:
            D = D.replace("code = run(in, h[0], out, h[1], &used);", "{ size_t lim = (size_t)h[3] >> 1; code = run(in, h[0], out, h[1], &used, h[3] == 1 ? NULL : &lim); }")
        (t / "drive.c").write_text(D)
        if f.suffix == ".nl":
            shutil.copy(f, t / "port.nl"); rc, o = sh(os.environ.get("PANK", "/tmp/pank-m19") + " --errors=some --emit-c-library port port.nl", t)
            if rc: return "REFUSED\n" + o
            u, w = "port.c", ""
        else: shutil.copy(f, t / "unit.c"); u, w = "unit.c", "-Wall -Wextra -Werror"
        with open(t / "cases", "wb") as g:
            for d, cap, fail, code, want, lim in cs: g.write(struct.pack("=6Q", len(d), cap, fail, 1 if lim is None else 2 * lim + (2 if not lim else 0), code, len(want)) + d + want)
        for name, cc in (("gcc -O2", "gcc-14 -O2"), ("clang -O2", "clang -O2"), ("sanitizers", "gcc-14 -g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all")):
            rc, o = sh(f"{cc} -std=gnu17 {w} -I. {u} drive.c {W} -o x", t)
            if rc: return f"BUILD FAILED ({name})\n" + o[-2500:]
            rc, o = sh("./x cases 0 progress", t); bad = [l for l in o.splitlines() if l.startswith("BAD")]
            if rc or bad or f"END {len(cs)}" not in o: return f"TESTS FAILED ({name})\n" + "\n".join(bad[:4]) + ("" if bad else "\n".join(o.splitlines()[:14]))
    return f"PASS\n{len(cs)} cases"
if __name__ == "__main__":
    o = main(pathlib.Path(sys.argv[1]).resolve(), int(sys.argv[2]), "--hidden" in sys.argv); print(o); sys.exit(not o.startswith("PASS"))
