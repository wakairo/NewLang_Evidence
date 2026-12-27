#!/usr/bin/env python3
"""C と Pank の同じ関門：python3 gate.py FILE STAGE [--hidden]。組み立て（警告は失敗）、試験（ASan と UBSan、確保の失敗、小さい cap、-O2 の2つ）。
流すたびに、LOG（環境変数。無ければ書かない）へ、時刻、結果、ファイルの写しを残す。STAGE は 1（変更の前と α）か 2（β）"""
import hashlib, json, os, pathlib, random, re, shutil, struct, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import model
PANK = os.environ.get("PANK", "/tmp/pank-m19")
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free"
SAN = "-g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all"


def sh(c, t, s=300):
    p = subprocess.run(c, shell=True, cwd=t, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=s)
    return p.returncode, p.stdout.decode(errors="replace")


def cases(stage, hidden):
    src = list(model.hidden(stage, 7, 1500)) if hidden else list(model.public(stage)) + list(model.randoms(stage, 1, 300))
    r, out = random.Random(3), []
    for _, d in src:
        if not model.allowed(stage, d, 0):
            continue
        code, want = model.run(stage, d, 1 << 40)
        out.append((d, len(want), 0, code, want))
        if want and r.random() < .5:
            cap = r.choice((len(want) - 1, r.randrange(len(want))))
            c, w = model.run(stage, d, cap)
            out.append((d, cap, 0, c, w))
        if r.random() < .3:
            out += [(d, len(want), k, code, want) for k in (1, 2)]
    return out


def gate(f, stage, hidden):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for x in ("drive.c", "base/run.h"):
            shutil.copy(HERE / x, t)
        if f.suffix == ".nl":
            shutil.copy(f, t / "port.nl")
            rc, o = sh(f"{PANK} --errors=some --emit-c-library port port.nl", t)
            if rc:
                return "refused", o
            unit, warn = "port.c", ""
        else:
            shutil.copy(f, t / "unit.c"); unit, warn = "unit.c", "-Wall -Wextra -Werror"
        cs = cases(stage, hidden)
        with open(t / "cases", "wb") as g:
            for d, cap, fail, code, want in cs:
                g.write(struct.pack("=6Q", len(d), cap, fail, 1, code, len(want)) + d + want)
        for name, cc in (("san", f"gcc-14 {SAN}"), ("gcc", "gcc-14 -O2"), ("clang", "clang -O2")):
            rc, o = sh(f"{cc} -std=gnu17 {warn} -I. {unit} drive.c {WRAP} -o {name}", t)
            if rc:
                return "build failed", o[-3000:]
            rc, o = sh(f"./{name} cases 0 progress", t)
            bad = [l for l in o.splitlines() if l.startswith("BAD")]
            if rc or bad or f"END {len(cs)}" not in o:
                return "tests failed", name + "\n" + "\n".join(bad[:5]) + ("" if bad else o[-1500:])
        return "pass", f"{len(cs)} cases"


if __name__ == "__main__":
    f = pathlib.Path(sys.argv[1]).resolve()
    t0 = time.time()
    s, o = gate(f, int(sys.argv[2]), "--hidden" in sys.argv)
    if os.environ.get("LOG"):
        with open(os.environ["LOG"], "a") as g:
            g.write(json.dumps({"at": t0, "sec": round(time.time() - t0, 1), "tool": "gate", "stage": sys.argv[2], "state": s, "text": o[:3000], "src": f.read_text()}) + "\n")
    print(s.upper()); print(o)
    sys.exit(s != "pass")
