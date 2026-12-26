"""inside.py COMPILER: the same question inside the function: after the join, and at the
start of the next iteration; and a Return below a loan."""
import collections, itertools, re, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from forms import *
cc = sys.argv[1]; T = Path(tempfile.mkdtemp()); X = []; EM = "fn main() -> unit { unit }\n"
TG = {"scalar": ("w: ref<write,usize>", "store(w, usize(%d));", "read(w)"), "field": ("w: ref<write,P>", "store(w@a, usize(%d));", "read(w@a)"), "ring": ("w: ref<write,Ring>", "store(w@head, usize(%d));", "read(w@head)")}
for res, (tn, (formal, wr, rd)) in itertools.product(RES, TG.items()):
    ty, found, missed, _ = RES[res]; own = res in OWN; h = f"h: {H}, " if own else ""; M0 = "release_heap(h); " if own and res != "heap" else ""
    guard = f"if (len(s) < usize(5)) {{ {M0}return {missed}; }} else {{ unit }}; "; use = f"let q = {rd}; let v = read(element(s, q)); "
    head = DECL + f"fn find({formal}, s: span<read,u8>, {h}n: usize) -> {ty} {{ {guard}{wr % 2} "
    for a, b in itertools.product((0, 3, 9), repeat=2):
        A, B = wr % a if a else "", wr % b if b else ""
        for shape, e in {"if": f"if (n > usize(1)) {{ {A} {found} }} else {{ {B} {M0}{missed} }}", "match": f"match pick(n) {{ Some(k) => {{ {A} {found} }}, None => {{ {B} {M0}{missed} }}, }}",
            "break": f"loop (i = usize(0)) {{ if (i < n) {{ if (i == usize(1)) {{ {A} break {found}; }} else {{ continue(i + usize(1)); }} }} else {{ {B} {M0}break {missed}; }} }}"}.items():
            X.append(((res, tn, shape, a, b), 9 in (a, b), head + f"let r = {e}; {use}r }}\n"))
        # an iteration writes a and goes on; one that returns writes b
        for shape, last in (("next-return", f"{M0}return {missed};"), ("next-break", "break unit;")):
            t = "" if shape == "next-return" else f"; {M0}{missed}"
            X.append(((res, tn, shape, a, b), a == 9, head + f"loop (i = usize(0)) {{ if (i < n) {{ {use}if (i == usize(1)) {{ {B} return {found}; }} else {{ {A} continue(i + usize(1)); }} }} else {{ {last} }} }}{t} }}\n"))
    if own:
        F = f"return {found};"
        for shape, bd in {"lent": f"loan_write(h) {{ |x| if (n == usize(3)) {{ {F} }} else {{ unit }} }}; {F}", "lent-loop": f"loop (i = usize(0)) {{ if (i < n) {{ loan_write(h) {{ |x| if (i == usize(1)) {{ {F} }} else {{ put(array_span(x), i, u8(1)) }} }}; continue(i + usize(1)); }} else {{ {F} }} }}"}.items():
            X.append(((res, tn, shape, 0, 0), True, head + bd + " }\n"))
            X.append(((res, tn, shape + "-right", 0, 0), False, head + bd.replace(f"if (n == usize(3)) {{ {F} }} else {{ unit }}", "unit").replace(f"if (i == usize(1)) {{ {F} }} else {{ put(array_span(x), i, u8(1)) }}", "put(array_span(x), i, u8(1))") + " }\n"))
def one(x):
    k, bad, s = x; p = T / ("-".join(map(str, k)) + ".nl"); p.write_text(s + EM); q = subprocess.run([cc, "--check", str(p)], capture_output=True, text=True); z = re.search(r"\[([A-Z0-9-]+)\]", q.stderr); return k, bad, "ok" if not q.returncode else z.group(1)
with ThreadPoolExecutor(4) as e: R = list(e.map(one, X))
print(len(R), collections.Counter((b, g) for _, b, g in R)); print("FALSE", [k for k, b, g in R if b and g == "ok"][:9]); print(collections.Counter((k[2], k[3], k[4], g) for k, b, g in R if not b and g != "ok")); print(T)
