#!/usr/bin/env python3
"""What the evidence for a program outside the compiler rests on, and whether that still stands (#2677, a trial). usage:
  ledger.py collect FOLDER SCRIPT SOURCE [NEWLANGC HEADER] > RECORD.json     runs SCRIPT in FOLDER, looks on at every call of CBMC, and writes down what was assumed
  ledger.py seal RECORD.json MEANING.json                                    notes in MEANING.json for which files it was written; to be done after they were read
  ledger.py ask RECORD.json MEANING.json SOURCE [--json]                     says for every property whether there is a ground for it
The machine collects what is taken as given: every __CPROVER_assume that a check can reach, calls that go somewhere else than in the program, functions
without a body, loops that are cut, memory that is always there. What that means nobody can read from it: a person writes it in MEANING.json,
and what is not written there is told as not known. Nothing here is a proof; it only tells which results lean on which."""
import collections, difflib, hashlib, json, os, re, shutil, subprocess, sys, tempfile
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
LIBRARY = set("malloc calloc realloc free memcpy memmove memset memcmp strlen strcmp strcpy abort exit _Exit quick_exit".split())          # CBMC brings these; how they can end quietly is looked at apart
SHIM = """#!/bin/bash
n=$(mktemp -d "$LEDGER/XXXXXX"); for a in "$@"; do printf '%s\\n' "$a" >>$n/args; [[ $a != -* && -f $a ]] && cp "$a" $n/model && basename "$a" >$n/name; done
PATH=$LEDGER_PATH cbmc "$@" | tee $n/out; r=${PIPESTATUS[0]}; echo $r >$n/exit; exit $r
"""
def listing(gb, entry=None):
    """{function: [(instruction without its place, file, line)]} of what can be reached."""
    t = subprocess.run(["goto-instrument", "--drop-unused-functions", "--show-goto-functions", gb], capture_output=True, text=True).stdout if entry is None else subprocess.run(["goto-instrument", "--show-goto-functions", gb], capture_output=True, text=True).stdout
    F, here, at = {}, None, (None, 0)
    for l in t.splitlines():
        if (m := re.match(r"(\S+) /\* (\S+) \*/$", l)): here = F.setdefault(m[2], [])
        elif here is not None and (m := re.match(r"\s*// \d+(?: file (\S+))?(?: line (\d+))?", l)): at = (m[1], int(m[2] or 0))
        elif here is not None and l.strip() and l[0] != "^" and not l.strip().startswith("//"): here.append((re.sub(r"^\d+: ", "", l.strip()), *at))
    if entry is not None: return F
    live, todo = set(), ["__CPROVER__start"]; held = collections.defaultdict(set)       # what a pointer to a function can be
    for b in F.values():
        for x, _, _ in b:
            for g in re.findall(r"address_of\(([\w$]+)\)", x):
                if g in F: held[(re.match(r"ASSIGN ([\w$]+) :=", x) or ["", ""])[1]].add(g)
    while todo:
        f = todo.pop()
        if f in live: continue
        live.add(f)
        for c in calls(F.get(f, [])): todo += held.get(c[1:]) or set().union(*held.values()) if c[0] == "*" else [c]
    return {f: b for f, b in F.items() if f in live}
FALSE = ("ASSERT false", "ASSERT 0 ≠ 0"); NEVER = ("ASSUME false", "ASSUME 0 ≠ 0")
def calls(body): return [m[1] for x, _, _ in body if (m := re.match(r"CALL (?:.*? := )?(\*?[\w$:]+)\(", x))]
def reached(model, args, seconds=300):
    """{(function, line, text): whether any run comes to this assertion}; None if CBMC does not say. An assertion that no run comes to holds without saying anything."""
    keep, i = [], 0
    while i < len(args):
        if args[i] in ("--unwind", "--unwindset", "--object-bits", "--sat-solver"): keep += args[i:i + 2]; i += 1
        elif args[i].startswith("--malloc") or args[i] == "--no-malloc-may-fail": keep.append(args[i])
        i += 1
    try: t = subprocess.run(["cbmc", model, *keep, "--cover", "assertion"], capture_output=True, text=True, timeout=seconds).stdout
    except subprocess.TimeoutExpired: return None
    return {(m[2], m[1], m[3]): m[4] == "SATISFIED" for m in re.finditer(r"^\[[^\]]+\] file \S+ line (\d+) function (\S+) (.*): (SATISFIED|FAILED|UNSATISFIABLE)$", t, re.M)} or None
def source_text(folder, file, line, goto, nth, of):
    """The words of the assumption as they are written, or what CBMC makes of them. nth, of: it is the nth of so many of that line; where the text has another number of them, a macro hides some."""
    try: t = open(os.path.join(folder, file)).read()
    except (OSError, TypeError): return goto
    at = sum(len(l) + 1 for l in t.split("\n")[:line - 1]); end = (t + "\n").index("\n", at); found = []
    for m in re.finditer(r"__CPROVER_assume\(", t[:end]):
        k, j = 1, m.end()
        while k and j < len(t): k += (t[j] == "(") - (t[j] == ")"); j += 1
        if j > at: found.append(re.sub(r"\s+", " ", t[m.end():j - 1]).strip())
    if len(found) == of: return found[nth]
    return re.sub(r"\s+", " ", t[at:end]).strip() if of == 1 and not found else f"{goto} (line {line})"
def collect(folder, script, source, cc=None, header=None):
    d = tempfile.mkdtemp(); log, bin_ = d + "/log", d + "/bin"; os.mkdir(log); os.mkdir(bin_); open(bin_ + "/cbmc", "w").write(SHIM); os.chmod(bin_ + "/cbmc", 0o755); before = {source: sha(source)}
    files = {f: sha(os.path.join(folder, f)) for f in sorted(os.listdir(folder)) if os.path.isfile(os.path.join(folder, f))}
    r = subprocess.run(["bash", script], cwd=folder, capture_output=True, text=True, env={**os.environ, "LEDGER": log, "LEDGER_PATH": os.environ["PATH"], "PATH": bin_ + ":" + os.environ["PATH"]})
    if sha(source) != before[source]: sys.exit("the source changed while its evidence ran")
    # the program as it is, for comparison
    real = {}; base, why = {}, None; stem = os.path.basename(source).rsplit(".", 1)[0]
    if cc:
        q = q_ = subprocess.run([cc, "--emit-c-library", d + "/" + stem, source, "--c-header", header, "--c-map"], capture_output=True, text=True); c = [d + f"/{stem}.c"]; shutil.copy(header, d)
        if not q.returncode: real = {m["c_name"]: m["function"] for m in map(json.loads, open(d + f"/{stem}_map.jsonl")) if "function" in m and "c_name" in m}
        if q.returncode: why = "the compiler refuses the program, so there is no C of it to compare with"
    else: c = [source]
    if not why:
        q = subprocess.run(["goto-cc", "-c", "-I", os.path.dirname(source), "-o", d + "/base.gb", *c], capture_output=True, text=True); base = listing(d + "/base.gb", "all") if not q.returncode else {}; why = None if base else "the program alone cannot be read: " + q.stderr[:200]
    base = {f: b for f, b in base.items() if not f.startswith("__CPROVER")}; C = {}
    for n in sorted(os.listdir(log)):
        p = os.path.join(log, n); name = open(p + "/name").read().strip().rsplit(".", 1)[0]; args = open(p + "/args").read().splitlines(); out = open(p + "/out").read()
        F = listing(p + "/model"); A = []
        for f, body in F.items():
            there = lambda file, line: [i for i, (x, g, l) in enumerate(body) if (g, l) == (file, line) and x.startswith("ASSUME ") and not (x in NEVER and i and body[i - 1][0].startswith(FALSE))]
            for i, (x, file, line) in enumerate(body):
                if x.startswith("ASSUME ") and not (file or "").startswith("<builtin") and not f.startswith("__CPROVER"):
                    if x in NEVER and i and body[i - 1][0].startswith(FALSE): continue          # only ends a run that was already told as a failure
                    t = f"{f}: {source_text(folder, file, line, x[7:], there(file, line).index(i), len(there(file, line)))}"; A.append(t) if t not in A else None
        other = sorted({f"{a} -> {b}" for f, body in F.items() if f in base and base[f] for a, b in pairs(calls(base[f]), calls(body))})
        told = [(m[1], m[3], m[4], m[2]) for m in re.finditer(r"^\[([^\]]+)\] (?:line (\d+) )?(.*): (SUCCESS|FAILURE|UNKNOWN|ERROR)$", out, re.M)]; flag = lambda x: x in args; unwind = args[args.index("--unwind") + 1] if flag("--unwind") else None
        cut_short = unwind and not flag("--unwinding-assertions"); cut = [f"loops end after {unwind} rounds"] if cut_short else []
        whole = listing(p + "/model", "all"); no_body = {c for f, b in F.items() for c in calls(b) if c[0] != "*" and not whole.get(c) and not c.startswith(("nondet", "__CPROVER", "__builtin")) and c not in LIBRARY}
        cut += sorted({"checks taken out: " + l.strip() for x in files for l in open(os.path.join(folder, x), errors="replace") if re.match(r"\s*#\s*pragma\s+CPROVER\s+check\s+(push|disable)", l) and "disable" in l})
        cut += sorted({f"ends quietly: {f} calls {c}" for f, b in F.items() if f in base for c in calls(b) if c in ("abort", "exit", "_Exit", "quick_exit")})
        cut += [] if any("nondet" in x.lower() for f, b in F.items() if f != "__CPROVER_initialize" and not f.startswith("malloc") for x, _, _ in b) else ["no input is left open"]
        see = reached(p + "/model", args); never_true = {(f, str(l)) for f, b in whole.items() for x, _, l in b if x.startswith(FALSE)}
        def seen(i, t, l):
            f = i.rsplit(".", 2)[0]
            if ".assertion." not in i or i.startswith("malloc."): return "its own"                                # a check of CBMC's own: nobody asks whether a run comes to it
            if (f, l) in never_true: return "not to be reached"                                                     # it says that nobody comes here
            return None if see is None else see.get((f, l, t), None)
        memory = ["memory is always there"] if any("malloc" in (x, x.rsplit("$", 1)[-1]) for b in F.values() for x in calls(b)) and not flag("--malloc-may-fail") else []
        C[name] = dict(arguments=[a for a in args if not a.startswith("/")], ended="VERIFICATION " in out, assumed=A, elsewhere=other, no_body=sorted(no_body | set(re.findall(r"no body for (?:callee|function) (\S+)", out))), cut=cut, memory=memory,
                       runs=sorted(f for f in F if f in base and base[f]), other_body=sorted(f for f in F if f in base and base[f] and not alike(base[f], F[f])), stands_in=sorted({c for f in F if f in base for c in calls(F[f]) if c not in base or not base[c]} & set(F) | {c for c in F if c not in base and any(f"address_of({c})" in x for x, _, _ in F.get("__CPROVER_initialize", []))}), comes_to_something=bool(see) and any(see.values()),
                       assertions=[dict(id=i, text=t, holds=h == "SUCCESS", ended=h in ("SUCCESS", "FAILURE"), reached=seen(i, t, l)) for i, t, h, l in told] + ([dict(id="unwinding", text=f"unwinding assertion: every loop ends within {unwind} rounds", holds=not any("unwinding assertion" in t and h != "SUCCESS" for _, t, h, _ in told), ended=True, reached="its own")] if unwind and not cut_short else []))
    name = lambda t: re.sub(r"\b[\w$]+\b", lambda m: real.get(m[0], m[0]), t)
    for K in C.values():
        for k in ("assumed", "elsewhere", "no_body", "runs", "other_body", "stands_in"): K[k] = [name(x) if k != "assumed" else x for x in K[k]]
    return dict(format=0, source=before[source], files=files, not_compared=why, accepted=None if not cc else not q_.returncode, program=sorted(name(f) for f in base if base[f]), said=dict(re.findall(r"^(P\d+) (\w+)", r.stdout, re.M)), checks=C, cbmc=subprocess.run(["cbmc", "--version"], capture_output=True, text=True).stdout.strip())
def pairs(a, b):
    """Calls that go elsewhere, in the order of the text."""
    return [(" ".join(a[i:j]) or "nothing", " ".join(b[k:l]) or "nothing") for t, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if t != "equal"]
def alike(a, b):
    w = lambda x: [re.sub(r"\b(CALL (?:.*? := )?)[\w$]+\(", r"\1f(", i) for i, _, _ in x]; clean = lambda L: [re.sub(r"\$link\d+|#\w+|return_value_[\w$]+", "", i) for i in L]; return clean(w(a)) == clean(w(b))

LAST = ("holds", "not known", "no ground", "gone", "old result", "broken")
SAY = {"holds": "根拠がある", "not known": "情報不足", "no ground": "根拠なし", "gone": "失効", "old result": "前の版の結果", "broken": "破れ"}
def ask(R, M, source):
    """{property: (state, [why], [what a person answers for])}. MEANING.json has
      grounds  {P: {"fails": pattern of its assertions, "needs": [arguments of CBMC], "by": [[check, ...], ...]}}, where one of the sets is enough and the first one can show it broken;
               the check "the compiler" is its acceptance of the source
      means    {what was collected, or "check / " and that, or "P / never run": {"is": [P, ...], "earlier": bool, "shown": ["check / text of an assertion"], "vouched": why}}
      files    the files of the evidence that the meanings were written for (`seal` writes them): a macro or a rule of the harness can change without the words that use it
      beside   {check: why what it says of a property does not count}
    `earlier`: it is assumed of a point before the one that it is shown for, as in an induction. An assertion that is named under `shown` leans on all that its own check assumes."""
    if sha(source) != R["source"]: return {p: ("old result", ["this was run on another program"], []) for p in M["grounds"]}
    other = sorted(f for f in {*R["files"], *M["files"]} if R["files"].get(f) != M["files"].get(f))
    if other: return {p: ("not known", ["the evidence is another one than the meanings were written for: " + ", ".join(other)], []) for p in M["grounds"]}
    S, todo = {}, list(M["grounds"])                                  # node: [[state by itself, [(what it leans on, earlier, for what)], why, vouched], one for each set]
    def given(by):
        """What these checks take as given: [(state, why)], [(node, earlier, what)], [vouched]"""
        bad, lean, vouched = [], [], []
        for c in by:
            if c == "the compiler":
                m = M["means"].get(c, {}).get("vouched"); bad += [("not known", "the compiler does not accept the source")] * (not R["accepted"]) + [("not known", "nobody wrote what its acceptance means")] * (not m); vouched.append(f"{c}: {m}"); continue
            K = R["checks"].get(c)
            if not K or not K["ended"]: bad.append(("not known", f"{c} did not run to its end")); continue
            bad += [("not known", f"{c}: no run comes to any assertion of it, or nobody looked")] * (not K["comes_to_something"])
            bad += [("not known", f"{c}: a loop was cut short")] * any("unwinding assertion" in a["text"] and not a["holds"] for a in K["assertions"])
            for x in [*K["assumed"], *("call " + x for x in K["elsewhere"]), *("no body: " + x for x in K["no_body"]), *("stand-in: " + x for x in K["stands_in"]), *("another body: " + x for x in K["other_body"]), *K["cut"], *K["memory"]]:
                m = M["means"].get(f"{c} / {x}") or M["means"].get(x) or {}; unknown = [q for q in m.get("is", []) if q not in M["grounds"]]
                if not any(m.get(k) for k in ("is", "shown", "vouched")) or unknown: bad.append(("not known", f"{c}: nobody wrote what this means: {x}")); continue
                lean += [(q, bool(m.get("earlier")), f"{c}: {x}") for q in m.get("is", [])] + [(t, bool(m.get("earlier")), f"{c}: {x}") for t in m.get("shown", [])]
                if m.get("earlier"): vouched.append(f"{c}: {x}: it is of a point before the one that it is used for")
                if m.get("vouched"): vouched.append(f"{c}: {x}: {m['vouched']}")
        return bad, lean, vouched
    while todo:
        n = todo.pop(0)
        if n in S: continue
        S[n] = []
        for by in M["grounds"][n]["by"] if n in M["grounds"] else [[n.partition(" / ")[0]]]:
            bad, lean, vouched = given(by); G = M["grounds"].get(n); text = n.partition(" / ")[2]
            mine = [(c, a) for c in by for a in R["checks"].get(c, {}).get("assertions", []) if (re.search(G["fails"], a["id"] + " " + a["text"]) if G else text and text in a["text"])]
            bad += [("broken" if a["ended"] else "not known", f"{c}: {a['text']}") for c, a in mine if not a["holds"]] + [("not known", "no assertion of these checks speaks of it")] * (not mine and by != ["the compiler"])
            come = {a["text"] for _, a in mine if a["reached"] not in (False, None)}; bad += [("not known", f"{c}: " + ("no run comes to: " if a["reached"] is False else "nobody looked whether a run comes to: ") + a["text"]) for c, a in mine if a["holds"] and a["text"] not in come]
            if G and by != ["the compiler"]:
                bad += [("not known", f"{c} ran without {x}") for c in by for x in G.get("needs", []) if x not in R["checks"].get(c, {}).get("arguments", [])]
                if R["not_compared"]: bad.append(("not known", R["not_compared"]))
                rest = [f for f in R["program"] if not any(f in R["checks"].get(c, {}).get("runs", []) for c in by)]; m = M["means"].get(n + " / never run", {})
                for f in rest:
                    if f in m.get("only", []) and m.get("vouched"): vouched.append(f"{f} is not run: {m['vouched']}")
                    else: bad.append(("not known", f"no check of these runs {f}"))
                bad += [("not known", f"{c} speaks of {n} too, and is not named for it") for c, K in R["checks"].items() if not any(c in b for b in G["by"]) and not M.get("beside", {}).get(c) and any(re.match(rf"(P\d+ )*{n}\b", a["text"]) for a in K["assertions"])]
            S[n].append([max([s for s, _ in bad] + ["holds"], key=LAST.index), lean, [w for _, w in bad], vouched]); todo += [q for q, _, _ in lean]
    def reach(n, seen):
        for _, lean, _, _ in S[n]:
            for q, earlier, _ in lean:
                if not earlier and q not in seen: seen.add(q); reach(q, seen)
        return seen
    now = {n: [x[0] for x in s] for n, s in S.items()}; why = {n: [dict.fromkeys(x[2]) for x in s] for n, s in S.items()}
    for n in S:
        if n in reach(n, set()):                                    # who leans on itself at the same point
            for i, s in enumerate(now[n]): now[n][i] = max(s, "no ground", key=LAST.index); why[n][i]["it is assumed for its own proof, at the same point"] = None
    def best(n): return "broken" if now[n][0] == "broken" else min(now[n], key=LAST.index)
    moved = True
    while moved:
        moved = False
        for n in S:
            for i, (_, lean, _, _) in enumerate(S[n]):
                for q, _, x in lean:
                    b = best(q)
                    if b == "holds": continue
                    s = max(now[n][i], b if b in ("not known", "no ground") else "gone", key=LAST.index); moved |= s != now[n][i]; now[n][i] = s; why[n][i][f"{x}: that is {q}"] = b
    out = {}
    for n in M["grounds"]:
        i = 0 if now[n][0] == "broken" else now[n].index(best(n)); out[n] = (best(n), [w + (f": {SAY[b]}" if b else "") for w, b in why[n][i].items()], S[n][i][3])
    return out

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--json"]
    if a[0] == "collect": print(json.dumps(collect(os.path.abspath(a[1]), a[2], *map(os.path.abspath, a[3:])), indent=1, ensure_ascii=False))
    elif a[0] == "seal":
        M = json.load(open(a[2])); M["files"] = json.load(open(a[1]))["files"]; json.dump(M, open(a[2], "w"), indent=1, ensure_ascii=False)
    else:
        R, M = json.load(open(a[1])), json.load(open(a[2])); D = ask(R, M, a[3])
        if "--json" in sys.argv: print(json.dumps({p: dict(state=s, why=w, vouched=v) for p, (s, w, v) in D.items()}, indent=1, ensure_ascii=False))
        else:
            for p, (s, w, v) in D.items():
                print(f"{p} {SAY[s]}（証拠は {R['said'].get(p, '無い')}）" + (f"　人が引き受けた仮定 {len(v)}" if v else ""))
                for x in w: print("    " + x)
