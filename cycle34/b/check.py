#!/usr/bin/env python3
"""Tries assurance.py on edits whose outcome is known from the edit itself.
usage: check.py NEWLANGC OUTDIR SEED EDITS_PER_PROGRAM FILE.nl...
What must not continue is worked out here from the raw text with a small reader of its own, not with the code under test."""
import collections, json, os, random, re, shutil, subprocess, sys
import assurance as A
cc, out, seed, per = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); files = sys.argv[5:]; os.makedirs(out, exist_ok=True); R = random.Random(seed)
bare = lambda t: re.sub(r"//[^\n]*", lambda m: " " * len(m[0]), t)
def functions(t):
    """name: (start, body start, end)"""
    b = bare(t); F = {}
    for m in re.finditer(r"\bfn\s+(\w+)\s*\(", b):
        i = m.end(); d = 1
        while d: d += {"(": 1, ")": -1}.get(b[i], 0); i += 1
        j = re.compile(r"[{;]").search(b, i).start()
        if b[j] == ";": F[m[1]] = (m.start(), j, j + 1); continue
        k = j + 1; d = 1
        while d: d += {"{": 1, "}": -1}.get(b[k], 0); k += 1
        F[m[1]] = (m.start(), j, k)
    return F
def graph(t):
    F = functions(t); b = bare(t); C = {n: {c for c in F if re.search(r"\b%s\s*\(" % c, b[j:k])} for n, (i, j, k) in F.items()}
    down = {n: set(C[n]) for n in F}
    for _ in F:
        for n in F: down[n] |= set().union(*(down[c] for c in down[n])) if down[n] else set()
    return C, down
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
    F = functions(t); n = R.choice(sorted(F)); i, j, k = F[n]; b = bare(t); what = R.choice(["number", "operator", "arguments", "parameter names", "statement", "assert added", "constant result", "field order"])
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
    else:
        m = [m for m in re.finditer(r"struct \w+ \{ (\w+: [^,{}]+), (\w+: [^,{}]+?)(,? \})", b)]; r = None
        if m: m = R.choice(m); r = t[:m.start(1)] + m[2] + ", " + m[1] + t[m.end(2):]; n = "type " + re.match(r"struct (\w+)", m[0])[1]
    return r and (what, n, r)
def raw_summary(t):
    p = f"{out}/s.nl"; open(p, "w").write(t); L = [json.loads(l) for l in subprocess.run([cc, "--audit-summaries", p], capture_output=True, text=True).stdout.splitlines()]
    return {l["function"]: l for l in L if "function" in l}, {l["definition"]: l["decided"] for l in L if "definition" in l}
total = collections.Counter(); false = []; kinds = collections.Counter(); needless = collections.Counter(); H = f"{out}/promise.h"; open(H, "w").write("x")
for f in files:
    t = open(f).read()
    if not accepted(t): continue
    p = f"{out}/old.nl"; q = f"{out}/new.nl"; open(p, "w").write(t)
    try: O = A.record(cc, p, "check", [H])
    except SystemExit as e: total["cannot be read: " + str(e)] += 1; continue
    total["programs"] += 1; total["rows"] += len(O["rows"]); F = functions(t)
    if set(F) != set(O["functions"]): total["my reader sees other functions"] += 1; continue
    S, by = raw_summary(t); tried = 0
    while tried < per:
        tried += 1; e = neutral(t) if R.random() < .4 else real(t)
        if e is None or not e[-1]: continue
        new = e[-1]
        if not accepted(new): total["refused edits"] += 1; continue
        open(q, "w").write(new); N = A.record(cc, q, "check", [H]); D = A.diff(O, N); total["edits"] += 1; kinds[e[0]] += 1
        if len(e) == 2:
            for r in D["rows"]:
                if r["after"] != "continues" and r["function"] not in ("quite_new_one",): needless[e[0], r["after"]] += 1
                needless[e[0], "all"] += 1
            continue
        g = e[1]; C, down = graph(new); C0, down0 = graph(t); S2, by2 = raw_summary(new)
        for r in D["rows"]:
            n = r["function"]; bad = None
            if g.startswith("type "): bad = re.search(r"\b%s\b" % g[5:], bare(new)[functions(new)[n][0]:functions(new)[n][2]]) and "it names the changed type"
            elif r.get("outside"): bad = n == g and e[0] == "parameter names" and "its signature changed"
            elif n == g: bad = "its own text changed"
            elif r["ground"] in ("unverified",): bad = g in down[n] | down0[n] and "what it calls changed"
            elif r["ground"] != "static": bad = (g in down[n] | down0[n] or any(n in X[c] and (g == c or g in X[c]) for X in (down, down0) for c in X)) and "what runs before or under it changed"
            else:
                body = lambda m: S2[m]["unused"] or by2.get(n) == "bodies"
                bad = any(c in C[n] and (S[c] != S2[c] and {**S[c], "at": 0} != {**S2[c], "at": 0} or body(c) and (g == c or g in down[c])) for c in C[n] if c in S and c in S2) and "what it goes by changed"
            total["rows judged"] += 1
            if bad:
                total["rows that must not continue"] += 1
                if r["after"] == "continues": false.append((f, e[0], g, r["id"], bad)); shutil.copy(p, f"{out}/false-{len(false)}-old.nl"); shutil.copy(q, f"{out}/false-{len(false)}-new.nl")
            elif r["after"] != "continues": needless["real edit", r["ground"], r["after"]] += 1
print(dict(total)); print(dict(kinds)); [print("needless", *k, v) for k, v in sorted(needless.items(), key=str)]; print("FALSE CONTINUES", len(false)); [print("  ", *x) for x in false[:15]]
