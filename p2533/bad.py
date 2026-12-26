"""bad.py COMPILER: break one duty of every right cell; all must stop at the
check of that duty, with the body of main and without it."""
import collections, subprocess, sys, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import forms
CC = sys.argv[1]; OUT = Path("bad"); OUT.mkdir(exist_ok=True)
SCOPE, USED, ARMS, LENT = "P5-SCOPE-OBLIGATION", "P3-USE-AFTER-CONSUME", "P6-AVAILABILITY-JOIN", "P3-REF-CONFLICT"
def breaks(cell, s):
    contract, payload, container, via, exit, taken = cell
    w = forms.Words(contract, payload, container); f = w.free; held = "a" if payload == "array" else "q"
    act = s.index("fn act("); att = s.index("fn attempt(")
    def sub(old, new, where, codes, last=False):
        part = s[where:]
        if old not in part: return None
        i = part.rindex(old) if last else part.index(old)
        return s[:where] + part[:i] + new + part[i+len(old):], codes
    r = {}
    at = s.index("fn settle(") if taken == "param" else att
    if contract in ("returns", "creates"):
        r["arm-loses"] = sub(f"{f}(k);", "", at, {SCOPE})
        r["arm-twice"] = sub(f"{f}(k);", f"{f}(k); {f}(k);", at, {USED})
        if taken != "late": r["arm-ignores"] = sub(f"{w.full}(k) => {{", f"{w.full}(_) => {{", at, None)
    if contract == "returns":
        r["callee-loses"] = sub(f"{f}(a);", "", act, {SCOPE, ARMS})
        r["callee-keeps-copy"] = sub(w.some("a"), f"{f}(a); {w.some('a')}" if exit == "end" else f"{w.some('a')}", act, {USED}) if exit == "end" else \
            sub(f"return {w.some('a')};", f"let t = {w.some('a')}; {f}(a); return t;", act, {USED})
        r["refusal-silent"] = sub(w.some("a"), w.none(), act, {SCOPE, ARMS})
    if contract in ("returns", "consumes"):
        line = "let r = " if taken != "spot" else "    match "
        if taken != "spot":
            r["caller-uses-after"] = sub(f"let r = ", f"let r0 = 0; ", att, None) if False else None
            i = s.index("let r = ", att); j = s.index("\n", i)
            r["caller-uses-after"] = (s[:j] + f" {f}({held});" + s[j:], {USED})
        r["caller-arm-releases-old"] = sub("release_heap(b);", f"release_heap(b); {f}({held});", att, {USED}) if taken in ("spot","local","join","late") else None
        r["caller-lends"] = None
        i = s.index(f"({held}, ok)", att) if taken != "join" else s.index(f"({held}, true)", att)
    if contract == "borrows":
        r["caller-loses"] = (s[:at] + s[at:].replace(f"{f}({held});", ""), {SCOPE})
        r["one-arm-releases"] = sub(f"{f}({held});", "", at, {ARMS, SCOPE})
        r["caller-twice"] = sub(f"{f}({held});", f"{f}({held}); {f}({held});", at, {USED})
    if contract == "consumes":
        r["callee-loses"] = sub(f"{f}(a);", "", act, {SCOPE})
        r["callee-twice"] = sub(f"{f}(a);", f"{f}(a); {f}(a);", act, {USED})
    if taken != "spot":
        i = s.index("let r = ", att); j = s.index("\n", i)
        if contract in ("returns", "creates"):
            r["result-dropped"] = (s[:j] + " release_heap(b);" + (f" {f}({held});" if False else "") + " return unit;" + s[j:], {SCOPE})
            if taken in ("local", "join"):
                r["result-twice"] = (s[:j] + f" match r {{ {w.empty} => {{ unit }}, {w.full}(z) => {{ {f}(z) }}, }};" + s[j:], {USED})
    r["b-lost"] = sub("release_heap(b);", "", at, {SCOPE, ARMS})
    return {k: v for k, v in r.items() if v}
def one(job):
    cell, label, text, codes = job
    p = OUT / ("-".join(cell) + "." + label + ".nl"); got = []
    for body in (text, text.replace(forms.MAIN, "fn main() -> unit { unit }\n")):
        p.write_text(body)
        x = subprocess.run([CC, "--check", str(p)], capture_output=True, text=True)
        m = re.search(r"\[([A-Z0-9-]+)\]", x.stderr); got.append(m.group(1) if x.returncode and m else "ACCEPTED" if not x.returncode else "?")
        lines = re.search(r"\.nl:(\d+):", x.stderr)
    p.write_text(text)
    return cell, label, codes, got
jobs = [(c, l, t, k) for c in forms.cells() for l, (t, k) in breaks(c, forms.program(*c)).items()]
with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, jobs))
n = collections.Counter(); 
for cell, label, codes, got in rows:
    ok = all(g != "ACCEPTED" and (codes is None or g in codes) for g in got)
    n[(cell[0], label, "ok" if ok else "XX", *got)] += 1
print(len(rows))
for k, v in sorted(n.items()): print(v, *k)
bad = [("-".join(r[0]), r[1], r[3]) for r in rows if "ACCEPTED" in r[3]]; print("accepted", len(bad), bad[:6])
