"""table.py COMPILER [--run]: verdict of every cell (CHECK, C17, empty main)."""
import os, re, subprocess, sys, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import forms
CC, RUN = sys.argv[1], "--run" in sys.argv
OUT = Path("out"); OUT.mkdir(exist_ok=True)
def code(r):
    if r.returncode == 0: return "ok"
    m = re.search(r"\[([A-Z0-9-]+)\]", r.stderr); return m.group(1) if m else f"rc{r.returncode}"
def one(cell):
    name = "-".join(cell); src = forms.program(*cell)
    p = OUT / f"{name}.nl"; p.write_text(src)
    e = OUT / f"{name}.e.nl"; e.write_text(src.replace(forms.MAIN, "fn main() -> unit { unit }\n"))
    run = lambda *a: subprocess.run(a, capture_output=True, text=True, timeout=100)
    v = code(run(CC, "--check", str(p))); ev = code(run(CC, "--check", str(e)))
    c = OUT / f"{name}.c"; r = run(CC, str(p)); cv = code(r); native = "-"
    if cv == "ok" and RUN:
        c.write_text(r.stdout); b = OUT / name
        g = run("gcc-14","-std=c17","-pedantic-errors","-Wall","-Wextra","-Werror","-fsanitize=address,undefined","-O1",str(c),"/home/user/NewLang_Compiler/tests/p2507/trace.c","-Wl,--wrap=malloc,--wrap=calloc,--wrap=free","-o",str(b))
        if g.returncode: native = "CC " + g.stderr[:200]
        else:
            native = "same"
            for f, want in forms.TRACES[cell[0]].items():
                x = subprocess.run([str(b)], capture_output=True, text=True, env=dict(os.environ, P2507_FAIL=str(f)))
                got = " ".join(t.split(":")[0] for t in x.stdout.split())
                if x.returncode or x.stderr or got != want: native = f"DIFF fail={f} rc={x.returncode} got={got} want={want} {x.stderr[:80]}"; break
            b.unlink()
    return cell, v, ev, cv, native
if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, forms.cells()))
    with open(OUT/"rows.tsv","w") as f:
        for r in rows: f.write("\t".join(("-".join(r[0]),)+r[1:])+"\n")
    n = collections.Counter((r[0][0], r[0][1], r[0][2]) + r[1:] for r in rows)
    for k, v in sorted(n.items()): print(v, *k)
