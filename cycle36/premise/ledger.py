#!/usr/bin/env python3
"""What the evidence for a program outside the compiler rests on, and whether that still stands (#2677, a trial). usage:
  ledger.py collect FOLDER SCRIPT SOURCE [NEWLANGC HEADER] > RECORD.json     runs SCRIPT in FOLDER, looks on at every call of CBMC, and writes down what was assumed
  ledger.py seal RECORD.json MEANING.json                                    notes in MEANING.json for which files it was written; to be done after they were read
  ledger.py ask RECORD.json MEANING.json SOURCE [--old=OLD.SOURCE] [--why] [--json]                     says for every property whether there is a ground for it
The machine collects what is taken as given: every __CPROVER_assume that a check can reach, calls that go somewhere else than in the program, functions
without a body, loops that are cut, memory that is always there. What that means nobody can read from it: a person writes it in MEANING.json,
and what is not written there is told as not known. Nothing here is a proof; it only tells which results lean on which."""
import collections, concurrent.futures, difflib, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
LIBRARY = set("malloc calloc realloc free memcpy memmove memset memcmp strlen strcmp strcpy abort exit _Exit quick_exit".split())          # CBMC brings these; how they can end quietly is looked at apart
SHIM = """#!/bin/bash
i=1; until mkdir "$LEDGER/$(printf %06d $i)" 2>/dev/null; do [ -d "$LEDGER" ] || exit 99; i=$((i + 1)); done; n=$LEDGER/$(printf %06d $i); for a in "$@"; do printf '%s\\n' "$a" >>$n/args; [[ $a != -* && -f $a ]] && cp "$a" $n/model && basename "$a" >$n/name; done
PATH=$LEDGER_PATH cbmc "$@" | tee $n/out; r=${PIPESTATUS[0]}; echo $r >$n/exit; exit $r
"""
class Bodies(dict):
    def __init__(s): s.label = {}
def ways(F, f):
    """Where the run can go on from each instruction of f."""
    b = F[f]; out = []
    for i, (x, _, _) in enumerate(b):
        m = re.match(r"(?:IF (.*) THEN )?GOTO (\d+)$", x); to = F.label.get((id(b), m[2])) if m else None; on = [i + 1] if i + 1 < len(b) else []
        out.append([] if x in NEVER or x == "END_FUNCTION" else on if not m or m[1] in ("false", "¬true") else [to] if m[1] in (None, "true", "¬false") else [to, *on])
    return out
def reach_from(W, i, without=None):
    S, todo = set(), [i]
    while todo:
        j = todo.pop()
        if j is None or j in S or j == without: continue
        S.add(j); todo += W[j]
    return S
def stuck(F, f):
    """The lines of f from which no way leads to its end, and no failure, though the run can come there: it goes round for ever. CBMC makes an assumption of some of these without a word."""
    W = ways(F, f); b = F[f]; return sorted({b[i][2] for i in reach_from(W, 0) if W[i] and b[i][2] and all(W[j] for j in reach_from(W, i))})
def waits(F, f):
    """The lines of f where a loop does nothing but ask whether to go on: CBMC takes it as given, without a word, that it ends, and so no run is left in which it does not."""
    b = F[f]; W = ways(F, f); idle = lambda i: b[i][0].startswith(("IF ", "GOTO ", "SKIP", "LOCATION")); D = {i: w if idle(i) else [] for i, w in enumerate(W)}
    return sorted({b[i][2] for i in D if D[i] and any(i in reach_from(D, j) for j in D[i])})
OWN = ("__CPROVER__start", "__CPROVER_initialize")
def builtin(F, f):
    """Is this body CBMC's own? The name does not tell: the harness can write a `free` too."""
    at = {g for _, g, _ in F.get(f, []) if g}; return f in OWN or bool(at) and all(g.startswith("<") for g in at)
def looks(F, program):
    """{function of the harness: [places where something is looked at]}: an assertion, a call of the program, or a call of a function of the harness that looks at something."""
    E = {f: [] for f in F if f not in program and not builtin(F, f)}; more = True
    while more:
        more = False
        for f, e in E.items():
            n = [i for i, (x, _, _) in enumerate(F[f]) if x.startswith("ASSERT ") and not x.startswith(FALSE) or any(c in program or E.get(c) for c in calls([F[f][i]]))]
            if n != e: E[f] = n; more = True
    return E
def no(x):
    """The contrary of a condition of CBMC, without two signs for it in a row."""
    k = 0
    for i, c in enumerate(x[1:] if x.startswith("¬(") else ""):
        k += (c == "(") - (c == ")")
        if not k: return x[2:-1] if i == len(x) - 2 else f"¬({x})"
    return f"¬({x})"
def conditions(F, f, places):
    """[(place, condition, line)]: what is looked at in f only if something is so. The other way out of the branch passes it by, be it a return or the end of an if."""
    W = ways(F, f); b = F[f]; end = len(b) - 1; out = []; start = reach_from(W, 0)
    for p in places:
        if p not in start: continue
        past = lambda i: end in reach_from(W, i, p)               # can one come from here to the end without p
        for i in sorted(start):
            if len(W[i]) == 2 and i != p and p in reach_from(W, i):
                a, c = (past(j) for j in W[i]); d, e = (p in reach_from(W, j) for j in W[i])
                if d != e or a != c: m = re.match(r"IF (.*) THEN", b[i][0])[1]; yes = d if d != e else c; out.append((p, m if yes else no(m), b[i][1], b[i][2], yes))
    return out
def narrowed(body):
    """The steps in which what may be any value is not used as it is: only handing it on, or to a type that is not wider, is known to leave it open. What is done with it later is not seen."""
    bits = lambda t: int(m[1]) if (m := re.search(r"bv\[(\d+)\]", t)) else 0; width = {m[1]: bits(m[2]) for x, _, _ in body if (m := re.match(r"DECL (\S*return_value_\w*nondet\S*) : (.*)", x))}; out = []
    for x, _, _ in body:
        v = re.sub(r"^ASSIGN .*? := |^CALL (?:.*? := )?\S+?(?=\()", "", x)
        for r in {m[0] for m in re.finditer(r"[\w:$]*return_value_\w*nondet[\w$]*", v)} if x.startswith(("ASSIGN ", "CALL ")) else []:
            w, e = v, re.escape(r) + r"(?![\w$])"
            while (m := re.search(rf"cast\({e}, ([^()]+)\)", w)): out += [x] if width.get(r, 0) < bits(m[1]) and width.get(r, 0) else []; w = w.replace(m[0], r)
            if re.search(rf"{e}(?! ≠ 0)(?=[^,)}}]*[^\s,)}}])(?! }})", w) or re.search(rf"\w\({e}", w) or re.search(rf"[^\s,({{:]\s+{e}", re.sub(r"[.\w]+=", "", w)): out.append(x)
    return list(dict.fromkeys(out))
def byhand(F, f, program, entry):
    """The steps of f, a function of the harness, that are not of the few kinds of which the machine can tell that every input comes to the program and every result is looked at as it is. Known are:
    a local variable without a value, or one that is set once, from nondet_...() as it is or in a type that is not wider; each of them handed to the program once; a result that is set once; a claim that compares a result; __CPROVER_assume of anything but a result (told apart). To take an address is not among them, so nothing of this can change by another way."""
    b = F[f]; T = {m[1]: m[2] for x, _, _ in b if (m := re.match(r"DECL (\S+) : (.*)", x))}; bits = lambda t: int(m[1]) if (m := re.match(r"(?:un)?signedbv\[(\d+)\]$", t or "")) else 0; scalar = lambda t: bool(re.match(r"(?:unsignedbv|signedbv|c_bool|floatbv)\[[\d:]+\]$", t or ""))
    sets = collections.Counter(m[1] for x, _, _ in b if (m := re.match(r"(?:ASSIGN|CALL) (\S+) := ", x))); once = lambda v: v in T and sets[v] == 1; used, out = set(), []; sign = lambda t: (t or "")[:1]; wider = lambda t, v: bits(T.get(v)) > 0 and (bits(t) >= bits(T[v]) and sign(t) == sign(T[v]) or bits(t) > bits(T[v]) and sign(T[v]) == "u")
    opened = {v for v in T if scalar(T[v]) and not sets[v] and "$tmp" not in v}; results = set()
    if f == entry: opened |= {m[0] for x, _, _ in b for m in re.finditer(rf"\b{re.escape(f)}::[A-Za-z_]\w*", x)}                   # what the entry is given is open: CBMC makes it so
    def whole(e):
        """Is e an open value as it is? It counts once: two places that are given the same one do not get every pair."""
        m = re.match(r"cast\(([\w:$]+), ([^()]+)\)$", e); v = m[1] if m else e
        if v not in opened or v in used or m and not 0 < bits(m[2]) <= bits(T.get(v)): return False
        used.add(v); return True
    def split(a):
        k, o = 0, [""]
        for c in a:
            k += (c in "({[") - (c in ")}]"); o = o + [""] if c == "," and not k else o[:-1] + [o[-1] + c]
        return [x.strip() for x in o if x.strip()]
    def plain(c):
        c = re.sub(r"cast\(-?\d+, [^()]+\)", "0", c); w = [(m[1], m[2]) for m in re.finditer(r"cast\(([\w:$.]+), ([^()]+)\)", c)]
        c = re.sub(r"cast\(([\w:$.]+), [^()]+\)", r"\1", c); said = [re.split(r"[<>=≤≥≠]", p) for p in re.sub("[()]", "", c).split("∧")]
        asked = lambda n: n in results or f != entry and re.match(rf"{re.escape(f)}::[A-Za-z_]\w*$", n)                    # what came out of the program, or, in a stand-in, what the program hands in
        return all(wider(t, v) for v, t in w) and bool(re.match(r"[\s\w:$.()<>=≤≥≠∧-]*$", c)) and any(len(s) == 2 and s[0].strip() != s[1].strip() and any(asked(n.strip()) for n in s) for s in said)
    for x, file, line in b:
        ok = x == "END_FUNCTION" or x.startswith(("DECL ", "DEAD ", "SKIP", "LOCATION", "GOTO ")) or x.startswith("ASSUME ") and not any(r and re.search(rf"{re.escape(r)}(?![\w$:])", x) for r in results) or x.startswith("ASSERT ") and (x.startswith(FALSE) or plain(x[7:].split(" // ", 1)[0]))
        if (m := re.match(r"ASSIGN (\S+) := (.*)", x)) and once(m[1]):
            if m[2].startswith('side_effect statement="nondet"') and scalar(T[m[1]]): opened.add(m[1]); ok = True
            elif scalar(T[m[1]]) and whole(m[2]): opened.add(m[1]); ok = True
            elif m[2] in results: results.add(m[1]); ok = True
        elif (m := re.match(r"CALL (?:(\S+) := )?([\w$]+)\((.*)\)$", x)) and m[2] in program and (not m[1] or once(m[1])): results.add(m[1]); ok = all([whole(a) for a in split(m[3])])
        elif (m := re.match(r"SET RETURN VALUE (.*)", x)): ok = whole(m[1])
        if not ok: out.append((x, file, line))
    return out
def symbols(gb):
    """{name: (type, first value)} of the types, the variables, the parameters and the constants of a model. The functions are looked at by their bodies."""
    t = subprocess.run(["goto-instrument", "--show-symbol-table", gb], capture_output=True, text=True).stdout; out = {}
    for m in re.finditer(r"^Symbol\.+: (.*)\n(?:(?!Symbol\.).*\n)*?Type\.+: ((?:.*\n)*?)Value\.+: ((?:.*\n)*?)Flags\.+:(.*)", t, re.M):
        if not re.search(r"\)\s*$", m[2]) and not m[1].startswith("__CPROVER") and "$tmp" not in m[1] and "file <" not in t[m.end():m.end() + 30]: out[m[1]] = (m[2].strip(), m[3].strip() if "static_lifetime" in m[4] and "extern" not in m[4] else "", "static_lifetime" in m[4])
    return out
READS = """#!/bin/bash
# what goto-cc reads, every header too; one file that it cannot tell is a gap
a=(); skip=; for x in "$@"; do if [ "$skip" ]; then skip=; continue; fi; case $x in -o|--function) skip=1;; -c|*.gb|*.o) ;; *) a+=("$x");; esac; done
for x in "$@"; do [[ $x == *.c ]] && { (PATH=$LEDGER_PATH gcc -M -D__CPROVER__ "${a[@]}" 2>>$LEDGER.gap || echo "gcc -M ${a[*]}" >>$LEDGER.gap) | sed 's/^[^:]*: *//; s/\\\\$//' | tr ' ' '\\n' | grep . | while read f; do realpath "$f"; done >>$LEDGER.reads; break; }; done
for x in "$@"; do [[ $x == @* || $x == *.i ]] && echo "goto-cc $x" >>$LEDGER.gap; done
in=(); out=a.out; take=; for x in "$@"; do if [ "$take" ]; then out=$x; take=; elif [ "$x" = -o ]; then take=1; elif [[ $x != -* && $x != *.c && -f $x ]]; then in+=("$x"); fi; done; before=; [ "$in" ] && before=$(sha256sum "${in[@]}" | cut -c1-64)
PATH=$LEDGER_PATH goto-cc "$@"; r=$?; [ $r = 0 ] && [ -f "$out" ] && echo $(sha256sum "$out" | cut -c1-64) $before >>$LEDGER.made; exit $r
"""
CHANGES = """#!/bin/bash
# which model is made out of which
in=(); for x in "$@"; do [[ $x != -* && -f $x ]] && in+=("$x"); done; before=; [ "$in" ] && before=$(sha256sum "${in[@]}" | cut -c1-64)
PATH=$LEDGER_PATH goto-instrument "$@"; r=$?; out=${@: -1}; [ $r = 0 ] && [ "$before" ] && [ -f "$out" ] && echo $(sha256sum "$out" | cut -c1-64) $before >>$LEDGER.made; exit $r
"""
def listing(gb, entry=None):
    """{function: [(instruction without its place, file, line)]} of what can be reached."""
    t = subprocess.run(["goto-instrument", "--drop-unused-functions", "--show-goto-functions", gb], capture_output=True, text=True).stdout if entry is None else subprocess.run(["goto-instrument", "--show-goto-functions", gb], capture_output=True, text=True).stdout
    F, here, at = Bodies(), None, (None, 0)
    for l in t.splitlines():
        if (m := re.match(r"(\S+) /\* (\S+) \*/$", l)): here = F.setdefault(m[2], [])
        elif here is not None and (m := re.match(r"\s*// \d+(?: file (\S+))?(?: line (\d+))?", l)): at = (m[1], int(m[2] or 0))
        elif here is not None and l.strip() and l[0] != "^" and not l.strip().startswith("//"):
            if (m := re.match(r"(\d+): ", l.strip())): F.label[id(here), m[1]] = len(here)
            here.append((re.sub(r"^\d+: ", "", l.strip()), *at))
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
    for f in [f for f in F if f not in live]: F.pop(f)
    return F
FALSE = ("ASSERT false", "ASSERT 0 ≠ 0"); NEVER = ("ASSUME false", "ASSUME 0 ≠ 0")
def calls(body): return [m[1] for x, _, _ in body if (m := re.match(r"CALL (?:.*? := )?(\*?[\w$:]+)\(", x))]
PLAIN = set("--bounds-check --pointer-check --pointer-primitive-check --pointer-overflow-check --unsigned-overflow-check --signed-overflow-check --conversion-check --div-by-zero-check --undefined-shift-check --float-overflow-check --nan-check --memory-leak-check --memory-cleanup-check --unwinding-assertions --slice-formula --malloc-may-fail --malloc-fail-null --no-malloc-may-fail --no-standard-checks --trace --no-self-loops-to-assumptions".split())
NEEDED = "--bounds-check --pointer-check --div-by-zero-check --undefined-shift-check --signed-overflow-check".split()      # without these a program can go on after what C does not define, and what is shown after that says nothing
KINDS = [x for x in "--bounds-check --pointer-check --pointer-primitive-check --pointer-overflow-check --unsigned-overflow-check --signed-overflow-check --conversion-check --div-by-zero-check --undefined-shift-check --memory-leak-check".split()]
VALUED = {"--unwind", "--object-bits", "--sat-solver"}
def strange(args):
    """The arguments of CBMC that are not known here to be harmless or looked at: the list is of those that may pass, not of those that may not."""
    out, models, i = [], 0, 0
    while i < len(args):
        if args[i] in VALUED and i + 1 < len(args): i += 1
        elif args[i][0:1] != "-": models += 1
        elif args[i] not in PLAIN: out.append(args[i])
        i += 1
    return [f"argument of CBMC: {x}" for x in out] + ["CBMC was not given one model"] * (models != 1)
STEPS = ("ASSIGN", "CALL", "IF", "GOTO", "ASSUME", "ASSERT", "DECL", "DEAD", "SKIP", "END_FUNCTION", "SET RETURN VALUE", "LOCATION", "ARRAY_COPY", "ARRAY_SET", "ARRAY_REPLACE", "INPUT", "OUTPUT", "ATOMIC_BEGIN", "ATOMIC_END", "EXPRESSION cast(", "HAVOC_OBJECT")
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
def about(body, i):
    """The variables that an assumption speaks of, with their blocks: two of one name are two. What came through a helper is followed back to what the helper was given."""
    out, todo, done = set(), [body[i][0]], set()
    while todo:
        for n in re.findall(r"[\w$]+(?:::[\w$]+)+", todo.pop()):
            if "$tmp" not in n and "return_value" not in n: out.add(n)
            elif n not in done: done.add(n); todo += [x.split(" := ", 1)[1] for x, _, _ in body[:i] if x.startswith((f"ASSIGN {n} := ", f"CALL {n} := "))]
    return sorted(out)
def source_text(folder, file, line, goto, nth, of, word="__CPROVER_assume"):
    """The words of the assumption as they are written, or what CBMC makes of them. nth, of: it is the nth of so many of that line; where the text has another number of them, a macro hides some."""
    try: t = open(os.path.join(folder, file)).read()
    except (OSError, TypeError): return goto
    at = sum(len(l) + 1 for l in t.split("\n")[:line - 1]); end = (t + "\n").index("\n", at); found = []
    for m in re.finditer(word + r"\(", t[:end]):
        k, j = 1, m.end()
        while k and j < len(t): k += (t[j] == "(") - (t[j] == ")"); j += 1
        if j > at: found.append(re.sub(r"\s+", " ", t[m.end():j - 1]).strip()) if word != "__CPROVER_assert" else found.append(re.sub(r"\s+", " ", re.sub(r',\s*"(?:[^"\\]|\\.)*"\s*$', "", t[m.end():j - 1])).strip())
    if len(found) == of: return found[nth]
    return re.sub(r"\s+", " ", t[at:end]).strip() if of == 1 and not found else f"{goto} (line {line})"
def written(folder, file, line, yes):
    """The condition of the one `if` of that line as it is written, or None. CBMC goes on where it is true (yes) or where it is not; it turns the `if` round, so that `yes` is where the `if` does not hold."""
    try: l = open(os.path.join(folder, file)).read().split("\n")[line - 1]
    except (OSError, TypeError, IndexError): return None
    m = [*re.finditer(r"\b(if|while|for|switch)\s*\(", l)]
    if len(m) != 1 or m[0][1] != "if" or re.search(r"\?|&&|\|\|", l[:m[0].start()]): return None
    k, j = 1, m[0].end()
    while k and j < len(l): k += (l[j] == "(") - (l[j] == ")"); j += 1
    return None if k or re.search(r"\?|&&|\|\|", l[m[0].end():]) else ("not " if yes else "") + f"({l[m[0].end():j - 1]})"
def collect(folder, script, source, cc=None, header=None):
    d = tempfile.mkdtemp(); log, bin_ = d + "/log", d + "/bin"; os.mkdir(log); os.mkdir(bin_); before = {source: sha(source)}; began = time.time(); root = os.path.dirname(source)
    for n, t in (("cbmc", SHIM), ("goto-cc", READS), ("goto-instrument", CHANGES)): open(f"{bin_}/{n}", "w").write(t); os.chmod(f"{bin_}/{n}", 0o755)
    files = {f: sha(os.path.join(folder, f)) for f in sorted(os.listdir(folder)) if os.path.isfile(os.path.join(folder, f))}
    near = {os.path.join(x, f): sha(os.path.join(x, f)) for x in {root, folder} for f in os.listdir(x) if os.path.isfile(os.path.join(x, f))}; near |= {os.path.realpath(header): sha(header)} if header else {}
    below = {os.path.join(x, f): sha(os.path.join(x, f)) for x, _, L in os.walk(root) for f in L if os.path.isfile(os.path.join(x, f))}
    r = subprocess.run(["bash", script], cwd=folder, capture_output=True, text=True, env={**os.environ, "LEDGER": log, "LEDGER_PATH": os.environ["PATH"], "PATH": bin_ + ":" + os.environ["PATH"]})
    if any(not os.path.isfile(f) or sha(f) != h for f, h in {**near, **before}.items()): sys.exit("the source or the evidence changed while it ran")
    lines = lambda x: open(log + x).read().splitlines() if os.path.exists(log + x) else []
    for f in lines(".reads"):                                          # what the script made itself out of the others is made again at every run
        if f in near or f.startswith(("/usr/include/", "/usr/lib/")) or not os.path.isfile(f): continue
        if below.get(f) == sha(f) or not f.startswith(root + "/") and os.stat(f).st_mtime < began: near[f] = sha(f)
    gap = ["what was read is not known: " + x for x in lines(".gap")[:3]]; made, M_ = set(), [l.split() for l in lines(".made")]
    while (more := {l[0] for l in M_ if set(l[1:]) <= made} - made): made |= more                    # a model that came about in our sight, all the way from the text; `before` of a goto-instrument that read none is never empty
    # the program as it is, for comparison
    real = {}; base, shape, why = {}, {}, None; stem = os.path.basename(source).rsplit(".", 1)[0]
    if cc:
        q = q_ = subprocess.run([cc, "--emit-c-library", d + "/" + stem, source, "--c-header", header, "--c-map"], capture_output=True, text=True); c = [d + f"/{stem}.c"]; shutil.copy(header, d)
        if not q.returncode: real = {m["c_name"]: m["function"] for m in map(json.loads, open(d + f"/{stem}_map.jsonl")) if "function" in m and "c_name" in m}
        if q.returncode: why = "the compiler refuses the program, so there is no C of it to compare with"
    else: c = [source]
    if not why:
        q = subprocess.run(["goto-cc", "-c", "-I", os.path.dirname(source), "-o", d + "/base.gb", *c], capture_output=True, text=True); base = listing(d + "/base.gb", "all") if not q.returncode else {}; shape = symbols(d + "/base.gb") if base else {}; why = None if base else "the program alone cannot be read: " + q.stderr[:200]
    base = {f: b for f, b in base.items() if not f.startswith("__CPROVER")}; C = {}
    names, used = {}, collections.Counter()
    for n in sorted(os.listdir(log)):                                  # in the order of their start; two of one name are two checks
        x = open(f"{log}/{n}/name").read().strip().rsplit(".", 1)[0] if os.path.exists(f"{log}/{n}/name") else "without a model"; used[x] += 1; names[n] = x if used[x] == 1 else f"{x} #{used[x]}"
    what = lambda i: "`" + i[0].split(" // ", 1)[1] + "`" if " // " in i[0] else "call of " + (calls([i]) or ["something"])[0]
    def look(n):
        p = os.path.join(log, n); name = names[n]; args = open(p + "/args").read().splitlines(); out = open(p + "/out").read()
        F = listing(p + "/model"); A = []; claims = {}; places = {}; under = {}; here = lambda file, line: f"{os.path.normpath(file)}:{line}" if file else None
        for f, body in F.items():
            there = lambda file, line: [i for i, (x, g, l) in enumerate(body) if (g, l) == (file, line) and x.startswith("ASSUME ") and not (x in NEVER and i and body[i - 1][0].startswith(FALSE))]
            for i, (x, file, line) in enumerate(body):
                if x.startswith("ASSUME ") and not builtin(F, f):
                    if x in NEVER and i and body[i - 1][0].startswith(FALSE): continue          # only ends a run that was already told as a failure
                    t = f"{f}: {source_text(folder, file, line, x[7:], there(file, line).index(i), len(there(file, line)))}"; t += f" [{', '.join(v_)}]" if (v_ := about(body, i)) else ""; A.append(t) if t not in A else None; places.setdefault(t, here(file, line))
                if x.startswith("ASSERT ") and " // " in x and not x.startswith(FALSE): L_ = [j for j, (y, g, l) in enumerate(body) if (g, l) == (file, line) and y.startswith("ASSERT ") and " // " in y]; claims[f, str(line), x.split(" // ", 1)[1]] = source_text(folder, file, line, x[7:].split(" // ")[0], L_.index(i), len(L_), "__CPROVER_assert")
        first = {f: next((here(g, l) for _, g, l in b if g and l), None) for f, b in F.items()}; files_of = {(f, str(l)): g for f, b in F.items() for _, g, l in b}
        other = sorted({f"{a} -> {b}" for f, body in F.items() if f in base and base[f] for a, b in pairs(calls(base[f]), calls(body))})
        told = [(m[1], m[3], m[4], m[2]) for m in re.finditer(r"^\[([^\]]+)\] (?:line (\d+) )?(.*): (SUCCESS|FAILURE|UNKNOWN|ERROR)$", out, re.M)]; flag = lambda x: x in args; unwind = args[args.index("--unwind") + 1] if flag("--unwind") else None
        cut_short = unwind and not flag("--unwinding-assertions"); cut = [f"loops end after {unwind} rounds"] if cut_short else []; cut += strange(args) + gap + ["what it was made of is not known: a tool was called by its place, or the model was there before"] * (sha(p + "/model") not in made if os.path.exists(p + "/model") else True)
        whole = listing(p + "/model", "all"); no_body = {c for f, b in F.items() for c in calls(b) if c[0] != "*" and not whole.get(c) and not c.startswith(("nondet", "__CPROVER", "__builtin")) and c not in LIBRARY}
        cut += sorted({"checks taken out: " + l.strip() for x in files for l in open(os.path.join(folder, x), errors="replace") if re.match(r"\s*#\s*pragma\s+CPROVER\s+check\s+(push|disable)", l) and "disable" in l})
        cut += sorted({f"ends quietly: {f} calls {c}" for f, b in F.items() if not builtin(F, f) for c in calls(b) if c in ("abort", "exit", "_Exit", "quick_exit")})
        mine = {f for f in F if not builtin(F, f)}; program = {f for f in F if base.get(f)}
        cut += sorted({f"goes round for ever: {f}" for f in mine if stuck(F, f)}); cut += [] if flag("--no-self-loops-to-assumptions") and flag("--unwinding-assertions") else sorted({f"a loop that only waits, and is taken to end: {f}" for f in mine if waits(F, f) and not stuck(F, f)})
        cut += sorted({f"calls through a pointer: {f}" for f in mine - program for c in calls(F[f]) if c[0] == "*"}); cut += sorted({f"an input that is not left fully open: {f} has a body" for f in mine - program if "nondet" in f.lower()}); cut += sorted({"step of a kind that is not known here: " + x.split("(")[0][:40] for f in mine for x, _, _ in F[f] if not x.startswith(STEPS)})
        for f, e in looks(F, program).items():
            for q, x, file, line, yes in conditions(F, f, e): x = written(folder, file, line, yes) or x; t = f"{f}: some things are looked at only if {x}"; cut.append(t) if t not in cut else None; places.setdefault(t, here(file, line)); w = what(F[f][q]); under.setdefault(t, []).append(w) if w not in under.get(t, []) else None
        now = symbols(p + "/model"); cut += sorted({f"not as in the program: {n.replace('::', ' ')}" for n, x in shape.items() if n in now and now[n] != x})
        cut += sorted({f"an input that is not left fully open: {f}: {x[:90]}" for f in mine - program for x in narrowed(F[f])})
        cut += [] if any("nondet" in x.lower() for f, b in F.items() if f != "__CPROVER_initialize" and not f.startswith("malloc") for x, _, _ in b) else ["no input is left open"]
        entry = (calls([i for i in F.get("__CPROVER__start", []) if not i[0].startswith("CALL __CPROVER")]) or [None])[-1]
        for f in sorted(mine - program):
            if (h := byhand(F, f, program, entry)): ls = sorted({l for _, _, l in h}); t = f"what the machine cannot read to the end: {f}, line {', '.join(map(str, ls))}"; cut.append(t); places.setdefault(t, here(*h[0][1:])); under.setdefault(t, [x[:120] for x, _, _ in h])
        begin = sorted(n for n, (t_, _, stays) in shape.items() if stays and not re.search(r"\bconst\b", t_) and any(re.search(rf"(?<![\w:$.]){re.escape(n)}(?![\w$:])", re.sub(rf"^(ASSIGN|CALL) {re.escape(n)}(?![\w$:])", "", x)) for f in program for x, _, _ in F[f] if x.startswith(STEPS) and not x.startswith("DECL")))
        cut += [f"starts at the first value of: {n}" for n in begin]
        see = reached(p + "/model", args); never_true = {(f, str(l)) for f, b in whole.items() for x, _, l in b if x.startswith(FALSE)}
        def seen(i, t, l):
            f = i.rsplit(".", 2)[0]
            if ".assertion." not in i or builtin(whole, f) or f not in whole: return "its own"                                # a check of CBMC's own: nobody asks whether a run comes to it
            if (f, l) in never_true: return "not to be reached"                                                     # it says that nobody comes here
            return None if see is None else see.get((f, l, t), None)
        memory = ["memory is always there"] if any(x.rsplit("$", 1)[-1] in ("malloc", "calloc", "realloc", "aligned_alloc") for b in F.values() for x in calls(b)) and not (flag("--malloc-may-fail") and flag("--malloc-fail-null")) else []
        C[name] = dict(run=int(n), arguments=[a for a in args if not a.startswith("/")], ended="VERIFICATION " in out, assumed=A, elsewhere=other, no_body=sorted(no_body | set(re.findall(r"no body for (?:callee|function) (\S+)", out))), cut=cut, memory=memory, under=under,
                       runs=sorted(f for f in F if f in base and base[f]), other_body=sorted(f for f in F if f in base and base[f] and not alike(base[f], F[f])), stands_in=sorted({c for f in F if f in base for c in calls(F[f]) if c not in base or not base[c]} & set(F) | {c for c in F if c not in base and any(f"address_of({c})" in x for b in F.values() for x, _, _ in b) or c not in base and not builtin(F, c) and (c in LIBRARY or c.startswith(("__CPROVER", "__builtin")))}), places={**places, **{"stand-in: " + f: w for f, w in first.items() if w}}, comes_to_something=bool(see) and any(see.values()),
                       assertions=[dict(id=i, text=t, claim=claims.get((i.rsplit(".", 2)[0], l, t)), holds=h == "SUCCESS", ended=h in ("SUCCESS", "FAILURE"), reached=seen(i, t, l), at=here(files_of.get((i.rsplit(".", 2)[0], l)), l)) for i, t, h, l in told] + ([dict(id="unwinding", text=f"unwinding assertion: every loop ends within {unwind} rounds", holds=not any("unwinding assertion" in t and h != "SUCCESS" for _, t, h, _ in told), ended=True, reached="its own")] if unwind and not cut_short else []))
    with concurrent.futures.ThreadPoolExecutor(3) as E: list(E.map(look, names))
    name = lambda t: re.sub(r"\b[\w$]+\b", lambda m: real.get(m[0], m[0]), t)
    for K in C.values():
        for k in ("assumed", "elsewhere", "no_body", "runs", "other_body", "stands_in"): K[k] = [name(x) if k != "assumed" else x for x in K[k]]
        K["places"] = {name(x) if x.startswith("stand-in") else x: w for x, w in K["places"].items()}
    words = re.sub(r"//[^\n]*", lambda m: " " * len(m[0]), open(source).read()) if cc else ""; believed = {}                # what the compiler takes on trust: it is told with the whole statement or declaration that it stands in
    for m in re.finditer(r"\b(unchecked|assert|trusted)\b", words):
        k = max(words.rfind(x, 0, m.start()) for x in ";{}") + 1; z = min([i for i in (words.find(x, m.end()) for x in ";{") if i >= 0] or [len(words)]); believed.setdefault("the compiler believes: " + re.sub(r"\s+", " ", words[k:z]).strip(), f"{os.path.basename(source)}:{words.count(chr(10), 0, m.start()) + 1}")
    for m in re.finditer(r"\bexport\b[^{;]*\b(ref|ptr|span)\b[^{;]*", words): believed[f"the compiler believes the callers of: {re.sub(r'[ \\t\\n]+', ' ', m[0]).strip()}"] = f"{os.path.basename(source)}:{words.count(chr(10), 0, m.start()) + 1}"
    return dict(format=1, believed=believed, source=before[source], near={os.path.relpath(f, root) if f.startswith(root + "/") else f: h for f, h in sorted(near.items()) if f != source}, same_name=sorted(x for x, k in used.items() if k > 1), compiler=sha(shutil.which(cc)) if cc else None, files=files, not_compared=why, accepted=None if not cc else not q_.returncode, program=sorted(name(f) for f in base if base[f]), said=dict(re.findall(r"^(P\d+) (\w+)", r.stdout, re.M)), checks=C, cbmc=subprocess.run(["cbmc", "--version"], capture_output=True, text=True).stdout.strip())
def pairs(a, b):
    """Calls that go elsewhere, in the order of the text."""
    return [(" ".join(a[i:j]) or "nothing", " ".join(b[k:l]) or "nothing") for t, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if t != "equal"]
def alike(a, b):
    w = lambda x: [re.sub(r"\b(CALL (?:.*? := )?)[\w$]+\(", r"\1f(", i) for i, _, _ in x]; clean = lambda L: [re.sub(r"\$link\d+|#\w+|return_value_[\w$]+", "", i) for i in L]; return clean(w(a)) == clean(w(b))

LAST = ("holds", "taken", "partly", "not known", "no ground", "gone", "old result", "broken")
SAY = {"holds": "根拠がある（コンパイラの受理）", "taken": "人が引き受けた", "partly": "一部だけ、人が引き受けた", "not known": "情報不足。意味は人が引き受ける", "no ground": "根拠なし", "gone": "失効", "old result": "前の版の結果", "broken": "破れ"}
UNSEEN = ["入力が全部来るか", "人が書いた意味（MEANING.json）の正しさ", "動かした関数の中の通らない枝", "CBMC と goto-cc とコンパイラの正しさ", "/usr/include の中のヘッダーの版"]      # of what a person wrote the machine tells facts only: it never says that there is a ground (#2677, 8311220174)
HEAD = {**SAY, "taken": "情報不足。意味は人が引き受けた", "partly": "情報不足。人が引き受けたのも、一部だけ", "gone": "未確認（前提が崩れ、証明は失効）", "broken": "破れている"}                          # a proof falls, a property does not: it is judged by the proofs that are left
def functions(text):
    """{name: (the line of each word, its words)} of the functions, types and the rest at the outer level of a source in Pank or in C, by the text alone."""
    blank = lambda m: re.sub(r"[^\n]", " ", m[0]); t = re.sub(r"//[^\n]*|/\*.*?\*/|^[ \t]*#[^\n]*", blank, text, flags=re.S | re.M); out, k, at = {}, 0, 0
    for m in re.finditer(r"[{}();]", t):
        x = m[0]; k += (x in "({") - (x in ")}")
        if k or x not in "};": continue
        q = [*re.finditer(r"\w+|[^\w\s]", t[at:m.end()])]; w = [y[0] for y in q]; lines = [t.count("\n", 0, at + y.start()) + 1 for y in q]; at = m.end()
        n = w[w.index("fn") + 1] if "fn" in w else next((w[i - 1] for i in range(1, len(w)) if w[i] == "("), w[1] if len(w) > 1 else None)
        if n and (len(w) > 1): out[n] = (lines, w)
    return out
def changed(old, new):
    """{name: the first line in the new source that differs, or None where it is gone} of all that differs."""
    a, b = functions(open(old).read()), functions(open(new).read()); out = {n: None for n in a if n not in b}
    for n, (lines, w) in b.items():
        v = a.get(n, ([], []))[1]
        if v != w: k = next((i for i, (x, y) in enumerate(zip(v, w)) if x != y), min(len(v), len(w))); out[n] = lines[0 if n not in a else min(k, len(w) - 1)]
    return out
def explain(R, M, D, source, old=None):
    """{property: [lines for the reader]}: what fell, why, where, and what would be a ground again."""
    out = {}; C = R["checks"]; new = changed(old, source) if old else {}; src = os.path.basename(source)
    def at(c, x): w = C.get(c, {}).get("places", {}).get(x); return f"（{w}）" if w else ""
    def faults(q):
        """Where q itself is broken: by the assertions that fail."""
        G = M["grounds"].get(q); c0, _, text = q.partition(" / "); hits = []
        for c in (G["by"][0] if G else [c0]):
            for a in C.get(c, {}).get("assertions", []):
                if not a["holds"] and a["ended"] and (re.search(G["fails"], a["id"] + " " + a["text"]) if G else text in a["text"]): hits.append((c, a))
        return hits
    def roots(q, seen=()):
        if faults(q): return [q]
        if q in seen: return []
        return list(dict.fromkeys(r for by in (M["grounds"][q]["by"] if q in M["grounds"] else [[q.partition(" / ")[0]]]) for c in by for x in C.get(c, {}).get("assumed", []) for m in [M["means"].get(f"{c} / {x}") or M["means"].get(x) or {}] for y in [*m.get("is", []), *m.get("shown", [])] for r in roots(y, (*seen, q))))
    def ran(c): return [f"{n}（{src}:{new[n]}）" for n in C.get(c, {}).get("runs", []) if new.get(n)]
    for p, (state, why, _) in D.items():
        L = []; Q = D.proofs.get(p, []); fallen = [q for q in Q if q["state"] == "gone"]; name = lambda q: "コンパイラの受理" if q["checks"] == ["the compiler"] else "、".join(q["checks"])
        for k, q in enumerate(Q): L.append(f"証明{k + 1}（{name(q)}）：{SAY[q['state']]}" + (f"（{M['by']}）" if q["state"] in ("taken", "partly") else "") + (f"。{'、'.join(q['covers'])}" if q["state"] == "partly" else "") + f"。{q['given']}")
        seen_ = list(dict.fromkeys(f"{c}「{a['claim']}」" + (f"（{a['at']}）" if a.get("at") else "") for by in M["grounds"][p]["by"] for c in by for a in C.get(c, {}).get("assertions", []) if a.get("claim") and re.search(M["grounds"][p]["fails"], a["id"] + " " + a["text"])))
        if seen_: L.append("実際に確かめた文：" + "、".join(seen_[:4]) + (f"、ほか {len(seen_) - 4}（--json に全部）" if len(seen_) > 4 else ""))
        mine = list(dict.fromkeys(c for by in M["grounds"][p]["by"] for c in by)) if Q and [q["checks"] for q in Q] != [["the compiler"]] else []; of = lambda w: [(c, x) for c in mine for x in C.get(c, {}).get("cut", []) if x.startswith(w)]
        if (x := [f"{c}「{y.partition(': ')[2]}」{at(c, y)}" for c in mine for y in C.get(c, {}).get("assumed", [])]): L.append("仮定の文と、それが指す変数：" + "、".join(x))
        if (x := dict.fromkeys(y.partition(": ")[2] for _, y in of("starts at the first"))): L.append("始めの値からだけ調べた変数：" + "、".join(x))
        if (x := dict.fromkeys(y.partition(": ")[2].replace(", line", " 行") for _, y in of("what the machine"))): L.append("機械が読み切れない行：" + "、".join(x))
        if state == "partly": L.append("次にする事：残りの範囲を示す検査を足す")
        if state == "broken" and any(q["state"] in LAST[:2] for q in Q): L.append("矛盾：反例があるのに、別の証明は成り立つと言っている（" + "、".join(name(q) for q in Q if q["state"] in LAST[:2]) + "）。どちらかが間違っている。直す前に調べる")
        if state == "broken":
            for c, a in faults(p)[:3]: L.append(f"破れた所：{c} の「{a['text']}」" + (f"（{a['at']}）" if a.get("at") else "") + (f"。この検査が動かす、前の版から変わった所：{'、'.join(ran(c))}" if ran(c) else ""))
            L.append("次にする事：ここを直し、証拠を流し直す")
        elif state == "gone":
            fell = []
            for c in M["grounds"][p]["by"][0]:
                for x in C.get(c, {}).get("assumed", []):
                    m = M["means"].get(f"{c} / {x}") or M["means"].get(x) or {}; R_ = [r for y in [*m.get("is", []), *m.get("shown", [])] for r in roots(y)]
                    if R_: L.append(f"使えない根拠：{c} は「{x.partition(': ')[2]}」{at(c, x)}を仮定している。頼る先は {'、'.join(dict.fromkeys([*m.get('is', []), *m.get('shown', [])]))}"); fell += R_
            for r in dict.fromkeys(fell):
                for c, a in faults(r)[:1]: L.append(f"崩れた前提：{r}。{c} の「{a['text']}」" + (f"（{a['at']}）" if a.get("at") else "") + "に反例がある" + (f"。この検査が動かす、前の版から変わった所：{'、'.join(ran(c))}" if ran(c) else ""))
            L.append(f"次にする事：前提を直して、証拠を全部流し直す。前提を直さないなら、上の仮定を外した検査で {p} を示す")
        elif state == "no ground": L.append("次にする事：互いに仮定している検査の片方を、その仮定なしで示す")
        elif state == "taken":
            G_ = collections.defaultdict(list)
            for w in _: a_, _s, b_ = w.rpartition(": "); G_[b_].append(a_)
            for b_, a_ in G_.items(): L.append(f"引き受けた文（{M['by']}）：{b_}　〔{'、'.join(dict.fromkeys(a_[:3]))}{f'、ほか {len(a_) - 3}' if len(a_) > 3 else ''}〕")
        elif state == "old result": L.append("次にする事：今のプログラムで collect を流し直す")
        elif state == "not known":
            for w in why[:6]: L.append("足りない物：" + w)
            L.append("次にする事：上の検査を直して流すか、仮定の意味を MEANING.json に書いて seal する")
        out[p] = L
    if new: out[""] = [f"前の版から変わった所：{'、'.join(f'{n}（{src}:{l}）' if l else f'{n}（無くなった）' for n, l in new.items())}"]
    return out
class Answers(dict):
    """What is told of each property; `proofs` has every set of checks by itself, as one can fall while another one stands."""
    def __init__(s, *a): super().__init__(*a); s.proofs = {}
def ask(R, M, source):
    """{property: (state, [why], [what a person answers for])}. MEANING.json has
      grounds  {P: {"fails": pattern of its assertions, "needs": [arguments of CBMC], "by": [[check, ...], ...]}}, where one of the sets is enough and the first one can show it broken;
               the check "the compiler" is its acceptance of the source
      means    {what was collected, or "check / " and that, or "P / never run": {"is": [P, ...], "earlier": bool, "shown": ["check / text of an assertion"], "vouched": why, "limits": what is looked at only, and what is left}}
      files    the files of the evidence that the meanings were written for (`seal` writes them): a macro or a rule of the harness can change without the words that use it
      by       who takes on that the meanings are right, and that every input comes: without a name nothing that a person wrote is more than `not known`
      beside   {check: why what it says of a property does not count}
    `earlier`: it is assumed of a point before the one that it is shown for, as in an induction. An assertion that is named under `shown` leans on all that its own check assumes."""
    if sha(source) != R["source"]: return Answers({p: ("old result", ["this was run on another program"], []) for p in M["grounds"]})
    root = os.path.dirname(os.path.abspath(source)); gone = [f for f in R["near"] if not os.path.isfile(os.path.join(root, f))]; moved = [f for f, h in R["near"].items() if f not in gone and sha(os.path.join(root, f)) != h]
    if moved: return Answers({p: ("old result", ["changed since the run: " + ", ".join(moved)], []) for p in M["grounds"]})
    if gone: return Answers({p: ("not known", ["read by the run, and not here: " + ", ".join(gone)], []) for p in M["grounds"]})
    other = sorted(f for f in {*R["files"], *M["files"]} if R["files"].get(f) != M["files"].get(f))
    if other: return Answers({p: ("not known", ["the evidence is another one than the meanings were written for: " + ", ".join(other)], []) for p in M["grounds"]})
    S, todo = {}, list(M["grounds"])                                  # node: [[state by itself, [(what it leans on, earlier, for what)], why, vouched], one for each set]
    def given(by):
        """What these checks take as given: [(state, why)], [(node, earlier, what)], [vouched]"""
        bad, lean, vouched = [], [], []
        for c in by:
            if c == "the compiler":
                m = M["means"].get(c, {}).get("vouched"); bad += [("not known", "the compiler does not accept the source")] * (not R["accepted"]) + [("not known", "nobody wrote what its acceptance means")] * (not m); vouched.append(f"{c}: {m}")
                for x, at in R["believed"].items():
                    m = M["means"].get(x, {}).get("vouched"); vouched.append(f"{x}: {m}") if m else bad.append(("not known", f"nobody wrote what this means: {x} ({at})"))
                continue
            K = R["checks"].get(c); bad += [("not known", f"{c} ran more than once; give each run a name of its own")] * (c in R["same_name"])
            if not K or not K["ended"]: bad.append(("not known", f"{c} did not run to its end")); continue
            bad += [("not known", f"{c}: no run comes to any assertion of it, or nobody looked")] * (not K["comes_to_something"])
            bad += [("not known", f"{c}: a loop was cut short")] * any("unwinding assertion" in a["text"] and not a["holds"] for a in K["assertions"])
            missing = [x[2:].removesuffix("-check") for x in NEEDED if x not in K["arguments"]]; missing = [] if re.match(r"[6-9]", R["cbmc"]) and "--no-standard-checks" not in K["arguments"] else missing
            bad += [("not known", f"{c}: CBMC finds a fault that no property names: {a['text']}") for a in K["assertions"] if not a["holds"] and a["ended"] and ".assertion." not in a["id"] and a["id"] != "unwinding" and not any(re.search(g["fails"], a["id"] + " " + a["text"]) for g in M["grounds"].values())][:3]
            for x in [*(["not looked for: " + ", ".join(missing)] if missing else []), *K["assumed"], *("call " + x for x in K["elsewhere"]), *("no body: " + x for x in K["no_body"]), *("stand-in: " + x for x in K["stands_in"]), *("another body: " + x for x in K["other_body"]), *K["cut"], *K["memory"]]:
                m = M["means"].get(f"{c} / {x}") or M["means"].get(x) or {}; unknown = [q for q in m.get("is", []) if q not in M["grounds"]]
                if not any(m.get(k) for k in ("is", "shown", "vouched", "limits")) or unknown: bad.append(("not known", f"{c}: nobody wrote what this means: {x}")); continue
                lean += [(q, bool(m.get("earlier")), f"{c}: {x}") for q in m.get("is", [])] + [(t, bool(m.get("earlier")), f"{c}: {x}") for t in m.get("shown", [])]
                if m.get("earlier"): vouched.append(f"{c}: {x}: it is of a point before the one that it is used for")
                if m.get("vouched"): vouched.append(f"{c}: {x}: {m['vouched']}")
                if m.get("limits"): bad.append(("partly", m["limits"]))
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
            S[n].append([max([s for s, _ in bad] + ["holds"], key=LAST.index), lean, [w for _, w in bad], vouched, bad]); todo += [q for q, _, _ in lean]
    def reach(n, seen):
        for _, lean, *_ in S[n]:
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
            for i, (_, lean, *_) in enumerate(S[n]):
                for q, _, x in lean:
                    b = best(q)
                    if b == "holds": continue
                    s = max(now[n][i], "not known" if b == "partly" else b if b in ("not known", "no ground") else "gone", key=LAST.index); moved |= s != now[n][i]; now[n][i] = s; why[n][i][f"{x}: that is {q}"] = b
    for n in M["grounds"]:                                           # a green check, and all of it with a meaning: even then it is a person who says so, and one who gives a name
        for k, by in enumerate(M["grounds"][n]["by"]):
            if by != ["the compiler"] and now[n][k] in ("holds", "partly"): now[n][k] = ("taken" if now[n][k] == "holds" else "partly") if M.get("by") else "not known"; why[n][k].update({} if M.get("by") else {"nobody gives a name for the meanings": None})
    def assumptions(by):
        """How much is taken as given, as a number; what it is stands in the record."""
        if by == ["the compiler"]: return f"コンパイラへの約束 {len(R['believed'])}"
        K = [R["checks"].get(c) for c in by]
        return f"仮定 {sum(len(k['assumed']) for k in K if k)}、そのほかに人が意味を書く物 {sum(len(k[x]) for k in K if k for x in ('elsewhere', 'no_body', 'stands_in', 'other_body', 'cut', 'memory'))}"
    out = Answers()
    for n in M["grounds"]:
        out.proofs[n] = [dict(checks=by, state=now[n][k], why=[w + (f": {SAY[b]}" if b else "") for w, b in why[n][k].items()], covers=[w for s, w in S[n][k][4] if s == "partly"], leans=sorted({q for q, _, _ in S[n][k][1]}), given=assumptions(by)) for k, by in enumerate(M["grounds"][n]["by"])]
        i = 0 if now[n][0] == "broken" else now[n].index(best(n)); out[n] = (best(n), [w + (f": {SAY[b]}" if b else "") for w, b in why[n][i].items()], S[n][i][3])
    return out

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x not in ("--json", "--why")]
    if a[0] == "collect": print(json.dumps(collect(os.path.abspath(a[1]), a[2], *map(os.path.abspath, a[3:])), indent=1, ensure_ascii=False))
    elif a[0] == "seal":
        M = json.load(open(a[2])); M["files"] = json.load(open(a[1]))["files"]; json.dump(M, open(a[2], "w"), indent=1, ensure_ascii=False)
    else:
        old = next((x[6:] for x in a if x.startswith("--old=")), None); R, M = json.load(open(a[1])), json.load(open(a[2])); D = ask(R, M, a[3]); X = explain(R, M, D, a[3], old)
        if "--json" in sys.argv: print(json.dumps({**{p: dict(state=s, why=w, vouched=v, told=X[p], proofs=D.proofs.get(p, [])) for p, (s, w, v) in D.items()}, "not looked at": UNSEEN}, indent=1, ensure_ascii=False))
        else:
            for l in X.get("", []): print(l)
            print("この道具が言わない物：" + "、".join(UNSEEN))
            for c, K in R["checks"].items():
                off = [x[2:].removesuffix("-check") for x in KINDS if x not in K["arguments"]] if not re.match(r"[6-9]", R["cbmc"]) or "--no-standard-checks" in K["arguments"] else []
                if off: print(f"{c} が見ていない種類の誤り：{'、'.join(off)}")
            for p, (s, w, v) in D.items():
                print(f"{p} {HEAD[s]}" + (f"（{M['by']}）" if s in ("taken", "partly") else "") + ("。ほかの証明は失効" if s in LAST[:3] and any(q["state"] == "gone" for q in D.proofs.get(p, [])) else "") + f"（証拠は {R['said'].get(p, '無い')}）" + (f"　人が引き受けた文 {len(v)}" if v else ""))
                for x in X[p]: print("    " + x)
                if "--why" in sys.argv: [print("      ・" + x) for x in w]
