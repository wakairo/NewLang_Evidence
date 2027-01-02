#!/usr/bin/env python3
"""Tries assurance.py on edits whose outcome is known from the edit itself.
usage: check.py NEWLANGC OUTDIR SEED EDITS_PER_PROGRAM FILE.nl...
What must not continue is worked out here from the raw text with a small reader of its own, not with the code under test."""
import collections, functools, json, os, random, re, shutil, subprocess, sys
import assurance as A
from check_text import bare, functions
cc, out, seed, per = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); files = sys.argv[5:]; os.makedirs(out, exist_ok=True); R = random.Random(seed)
def graph(t):
    F = functions(t); b = bare(t); C = {n: {c for c in F if re.search(r"\b%s\s*\(" % c, b[j:k])} for n, (i, j, k) in F.items()}
    down = {n: set(C[n]) for n in F}
    for _ in F:
        for n in F: down[n] |= set().union(*(down[c] for c in down[n])) if down[n] else set()
    return C, down
def together(t, C, down):
    """{n: all that can run in the same run}: what is above n, what is below that, and, where C is in it, all that C can start."""
    F = functions(t); b = bare(t); head = lambda n: re.search(r"(?:^|[};])\s*((?:unchecked\s+)?(?:export|extern)\s*\(c[^)]*\))?\s*$", b[:F[n][0]])
    mark = {n: (head(n) and head(n)[1]) or "" for n in F}; out = {n for n in F if "export" in mark[n]}; out |= {x for n in out for x in down[n]}; ext = {n for n in F if "extern" in mark[n]}; W = {}
    for n in F:
        w = {n} | {c for c in F if n in down[c]}; w |= {x for c in w for x in down[c]}; W[n] = w | out if w & (out | ext) else w
    return W
def accepted(t, name="try"):
    p = f"{out}/{name}.nl"; open(p, "w").write(t); return subprocess.run([cc, "--check", p], capture_output=True).returncode == 0
def locals_(t, F, n):
    i, j, k = F[n]; b = bare(t)[i:k]; w = set(re.findall(r"\blet (\w+) =|\|(\w+)\||(\w+): (?:[iu]\d+|usize|bool|ref|span)", b)); w = {x for y in w for x in y if x}
    return sorted(x for x in w if not re.search(r"@\s*%s\b|\b%s\s*[({<:]" % (x, x), b[j - i:]) and not re.search(r"\{[^{}=]*\b%s\b[^{}]*\}\s*=" % x, b) and not any(re.search(r"\b%s\b" % x, d) for d in re.findall(r"^(?:struct|sum)[^\n]*(?:\n(?!fn|export|struct|sum)[^\n]*)*", bare(t), re.M)))
def neutral(t):
    F = functions(t); n = R.choice(sorted(F)); i, j, k = F[n]; what = R.choice(["comment", "space", "another function", "local name", "function name", "order"])
    if what == "comment": at = R.choice([m.end() for m in re.finditer(r"\n", bare(t))] or [0]); return what, t[:at] + "// a note { ( fn x\n" + t[at:]
    if what == "space": at = R.choice([m.start() for m in re.finditer(r" (?=\S)", bare(t))]); return what, t[:at] + R.choice(["  ", "\n", "\n\n   "]) + t[at:]
    if what == "another function": return what, t + "\nfn quite_new_one(quite: u8) -> u8 { quite }\n"
    if what == "local name":
        L = locals_(t, F, n)
        if not L: return None
        x = R.choice(L); return what, t[:i] + re.sub(r"\b%s\b" % x, "other_word", t[i:k]) + t[k:]
    if what == "function name":
        if n == "main" or re.search(r"(export|extern)\s*\(c[^)]*\)\s*$", t[:i]): return None
        return what, re.sub(r"\b%s\b" % n, "renamed_one", t)
    parts = re.split(r"(?m)^(?=fn |export\(c)", t)
    if len(parts) < 3: return None
    a, z = R.sample(range(1, len(parts)), 2); parts = [p.rstrip("\n") + "\n" for p in parts]; parts[a], parts[z] = parts[z], parts[a]; return what, "".join(parts)
def real(t):
    F = functions(t); n = R.choice(sorted(F)); i, j, k = F[n]; b = bare(t); what = R.choice(["number", "operator", "arguments", "parameter names", "statement", "assert added", "constant result", "field order", "another callee", "names change places"])
    def sub(rx, f):
        m = [m for m in re.finditer(rx, b[j:k])]
        if not m: return None
        m = R.choice(m); s = f(m); return None if s is None or s == m[0] else t[:j + m.start()] + s + t[j + m.end():]
    if what == "number": r = sub(r"(?<=\()\d+(?=\))", lambda m: str(max(0, int(m[0]) + R.choice([-1, 1, 2]))))
    elif what == "operator": r = sub(r" (<=|>=|==|!=|<|>|\+|-|\*) ", lambda m: " " + R.choice(["<=", ">=", "<", ">", "==", "!="] if m[1] not in "+-*" else ["+", "-", "*"]) + " ")
    elif what == "arguments": r = sub(r"\b\w+\((\w+), (\w+)", lambda m: m[0].replace(f"({m[1]}, {m[2]}", f"({m[2]}, {m[1]}"))
    elif what == "parameter names":
        m = re.match(r"fn\s+\w+\s*\((\w+): ([^,()]+), (\w+): ([^,()]+)(?=[,)])", t[i:k]); r = None
        if m and m[2] == m[4]: r = t[:i] + m[0].replace(f"({m[1]}:", f"({m[3]}:").replace(f", {m[3]}:", f", {m[1]}:") + t[i + m.end():]
    elif what == "statement": r = sub(r"[;{] (\w+\([^;{}]*\);) ", lambda m: m[0].replace(m[1], ""))
    elif what == "assert added":
        m = re.search(r"(\w+): (u8|u16|u32|usize)", b[i:j]); r = m and t[:j + 1] + f" assert({m[1]} < {m[2]}(200));" + t[j + 1:]
    elif what == "constant result":
        m = re.search(r"-> (u8|u16|u32|usize|i32)\s*$", b[i:j]); m and not re.search(r"ref<write|span<write|HeapArray|ptr|sum", b[i:j]); r = m and t[:j] + "{ let kept = " + t[j:k] + f"; if (kept < {m[1]}(3)) {{ kept }} else {{ {m[1]}(3) }} }}" + t[k:]
    elif what in ("another callee", "names change places"):
        head = lambda x: re.sub(r"\w+(?=:)", "_", b[F[x][0]:F[x][1]]).replace(x, "_", 1); P = [(x, y) for x in F for y in F if x < y and head(x) == head(y) and "extern" not in t[max(0, F[x][0] - 30):F[x][0]] + t[max(0, F[y][0] - 30):F[y][0]]]
        if not P: return None
        x, y = R.choice(P); N = lambda q: functools.reduce(lambda u, iw: re.sub(r"\b%s\b" % iw[1], "#%d" % iw[0], u), enumerate([q, *re.findall(r"(\w+):", b[F[q][0]:F[q][1]])]), " ".join(b[F[q][0]:F[q][2]].split()))
        if N(x) == N(y): return None                                # two names for the same thing
        if what == "another callee": x, y = R.choice([(x, y), (y, x)]); r = sub(r"\b%s(?=\()" % x, lambda m: y)
        else: n = (x, y); r = t; A = sorted([(re.search(r"\bfn\s+(\w+)", t[F[q][0]:]).start(1) + F[q][0], q) for q in n], reverse=True); [r := r[:at] + (y if q == x else x) + r[at + len(q):] for at, q in A]
    else:
        m = [m for m in re.finditer(r"struct \w+ \{ (\w+: [^,{}]+), (\w+: [^,{}]+?)(,? \})", b)]; r = None
        if m: m = R.choice(m); r = t[:m.start(1)] + m[2] + ", " + m[1] + t[m.end(2):]; n = "type " + re.match(r"struct (\w+)", m[0])[1]
    return r and (what, n if isinstance(n, tuple) else (n,), r)
def raw_summary(t):
    p = f"{out}/s.nl"; open(p, "w").write(t); L = [json.loads(l) for l in subprocess.run([cc, "--audit-summaries", p], capture_output=True, text=True).stdout.splitlines()]
    return {l["function"]: l for l in L if "function" in l}, {l["definition"]: l["decided"] for l in L if "definition" in l}
def turned(S, g, t, new):
    """The summary of g with the two parameters that changed names called as they were before."""
    P, Q = (re.findall(r"(\w+): ", bare(x)[functions(x)[g][0]:functions(x)[g][1]]) for x in (t, new)); back = dict(zip(Q, P))
    def walk(x):
        if isinstance(x, dict): return {k: v if k in ("place", "kind", "holds", "function") else walk(v) for k, v in x.items()}
        return [walk(v) for v in x] if isinstance(x, list) else back.get(x, x) if isinstance(x, str) else x
    return {**S, g: walk(S[g])} if g in S else S
total = collections.Counter(); false = []; kinds = collections.Counter(); needless = collections.Counter(); H = f"{out}/promise.h"; open(H, "w").write("x")
for f in files:
    t = open(f).read()
    if not accepted(t): continue
    mode = R.choice(["check", "check", "assume"]); p = f"{out}/old.nl"; q = f"{out}/new.nl"; open(p, "w").write(t)
    try: O = A.record(cc, p, mode, [H])
    except SystemExit as e: total["cannot be read: " + str(e)] += 1; continue
    total["programs"] += 1; total["rows"] += len(O["rows"]); F = functions(t)
    if set(F) != set(O["functions"]): total["my reader sees other functions"] += 1; continue
    S, by = raw_summary(t); tried = 0
    while tried < per:
        tried += 1; e = neutral(t) if R.random() < .4 else real(t)
        if e is None or not e[-1]: continue
        new = e[-1]
        if not accepted(new): total["refused edits"] += 1; continue
        open(q, "w").write(new); N = A.record(cc, q, mode, [H]); D = A.diff(O, N); total["edits"] += 1; kinds[e[0]] += 1; kinds[mode] += 1
        if len(e) == 2:
            for r in D["rows"]:
                if r["after"] not in ("continues", "same behaviour") and r["function"] not in ("quite_new_one",): needless[e[0], r["after"]] += 1
                needless[e[0], "all"] += 1
            continue
        G = set(e[1]); g = e[1][0]; C, down = graph(new); C0, down0 = graph(t); S2, by2 = raw_summary(new); S2 = turned(S2, g, t, new) if e[0] == "parameter names" else S2; W, W0 = together(new, C, down), together(t, C0, down0); F2 = functions(new); b2 = bare(new)
        vouch = {m for m in F2 if re.search(r"\bunchecked\s+ref" + (r"|\bassert\s*\(" if mode == "assume" else ""), b2[F2[m][1]:F2[m][2]])}; near = lambda n: bool(G & (W[n] | W0[n]))
        for r in D["rows"]:
            n = r["function"]; bad = None
            if g.startswith("type "): bad = re.search(r"\b%s\b" % g[5:], b2[F2[n][0]:F2[n][2]]) and "it names the changed type"
            elif r.get("outside"): bad = n in G and e[0] == "parameter names" and "its signature changed"
            elif n in G: bad = "its own text changed"
            elif r["operation"] == "assert": bad = None                     # runs.py finds what is right for these by running them
            elif r["ground"] == "author": bad = near(n) and "what runs in the same run changed"
            elif any(near(m) for m in vouch & {n, *down[n]}) or mode == "assume" and any(G & {m, *down[m]} for m in vouch & W[n]) and any(x["operation"] == "assert" and x["function"] in W[n] and x["after"] != "continues" for x in D["rows"]): bad = "somebody vouches for what runs in the same run, and that changed"
            elif r["ground"] == "unverified": bad = G & (down[n] | down0[n]) and "what it calls changed"
            else:
                body = lambda m: S2[m]["unused"] or by2.get(n) == "bodies"
                bad = any(c in C[n] and (S[c] != S2[c] and {**S[c], "at": 0} != {**S2[c], "at": 0} or body(c) and G & ({c} | down[c])) for c in C[n] if c in S and c in S2) and "what it goes by changed"
                bad = bad or e[0] == "names change places" and G & C[n] and "it goes by another function" or e[0] == "assert added" and G & down[n] and "it has another premise"
            total["rows judged"] += 1
            if bad:
                total["rows that must not continue"] += 1
                if r["after"] in ("continues", "same behaviour"): false.append((f, e[0], g, r["id"], bad)); shutil.copy(p, f"{out}/false-{len(false)}-old.nl"); shutil.copy(q, f"{out}/false-{len(false)}-new.nl")
            elif r["after"] not in ("continues", "same behaviour"): needless["real edit", r["ground"], r["after"]] += 1
print(dict(total)); print(dict(kinds)); [print("needless", *k, v) for k, v in sorted(needless.items(), key=str)]; print("FALSE CONTINUES", len(false)); [print("  ", *x) for x in false[:15]]
