#!/usr/bin/env python3
"""A record of what holds in an accepted Pank program and on what grounds, and what a change does to it (#2677).

usage: assurance.py record NEWLANGC SOURCE.nl [--contracts check|assume] [--contract FILE]... [--cc "gcc-14 -O2"] > RECORD.json
       assurance.py diff OLD.json NEWLANGC NEW.nl [the same options] [--proofs PROOFS.json] [--json]
       assurance.py pin RECORD.json FUNCTION GUARANTEE [--proof FILE]...      an entry for PROOFS.json, which is a list of them

It reads the output of `newlangc --assurance`, and nothing else of the source. A diff makes the new record itself, so that no
record of another source can stand for it. FILE says what C promises and wants, or holds a proof; only its bytes are compared.

Every row has `rests_on`, a digest of all that it depends on but the names of other functions. It continues only if that digest
is the same, it goes by the same functions and the same premises, and everything that a person answers for in those premises
continues as well. Places are for the reader and are never compared."""
import argparse, bisect, hashlib, json, os, subprocess, sys, tempfile
HUMAN = ("external", "author", "unverified")
TRUSTED = ["the compiler, the C compiler, the C library and the machine are right",
           "the stack and the time suffice; memory that is not there is told by None", "C calls through the generated header"]
def sha(x): return hashlib.sha256(x if isinstance(x, bytes) else json.dumps(x, sort_keys=True).encode()).hexdigest()
def fail(text): sys.exit("assurance: " + text)

class Unit:
    """What the compiler told of one source, and the digests of its parts."""
    def __init__(s, cc, path, contracts):
        s.raw = open(path, "rb").read()
        r = subprocess.run([cc, "--contracts=" + contracts, "--assurance", path], capture_output=True, text=True)
        lines = [json.loads(l) for l in r.stdout.splitlines()]
        s.accepted = r.returncode == 0 and bool(lines) and "assured" in lines[-1]
        s.said = [l.replace(path + ":", "") for l in r.stderr.splitlines() if "error" in l]
        if open(path, "rb").read() != s.raw: fail("the source changed while it was read")
        if not s.accepted: return
        if lines[-1]["contracts"] != contracts: fail("the compiler checked another setting")
        s.version = lines[-1]["assured"]
        tokens = next(l["tokens"] for l in lines if "tokens" in l); D = [l for l in lines if "declares" in l]
        s.types = {d["name"]: d for d in D if d["declares"] == "type"}; s.f = {d["name"]: d for d in D if d["declares"] == "function"}
        for d in D: d["tokens"] = [t for t in tokens if d["byte"] <= t[0] < d["end"]]; d["rows"] = []; d["words"] = [t[1] for t in d["tokens"]]
        if sum(len(d["tokens"]) for d in D) != len(tokens): fail("a part of the source belongs to no declaration")
        s.summary = {l["function"]: l for l in lines if "function" in l}; s.by = {l["definition"]: l for l in lines if "definition" in l}
        s.whole = any("route of its own" in (l["opened"] or "") or "every body" in (l["opened"] or "") for l in s.by.values())
        # A name is a local where the compiler says so, and only if it means nothing else anywhere in the function.
        fixed = set(s.types) | set(s.f) | {"None", "Some"} | {w for d in s.types.values() for w in d["words"]}
        for d in s.f.values():
            new = set(d["locals"]) - set(d["fields"]); here = new | set(d["uses"])
            d["local"] = {w for b, w in d["tokens"] if b in new} - {w for b, w in d["tokens"] if b not in here} - fixed
        for o in (l for l in lines if "operation" in l):
            d = next((d for d in s.f.values() if d["byte"] <= o["byte"] < d["end"]), None)
            if d is None: fail("an operation belongs to no function")
            o["index"] = next(i for i, t in enumerate(d["tokens"]) if t[0] >= o["byte"])
            if not any(x["index"] == o["index"] and x["operation"] == o["operation"] for x in d["rows"]): d["rows"].append(o)
        s.calls = {n: [] for n in s.f}
        for n, d in s.f.items():
            d["rows"].sort(key=lambda o: o["index"]); w = d["words"]; d["open"] = s.opening(d)
            s.calls[n] = list(dict.fromkeys(x for x in w[d["open"]:] if x in s.f))
        s.down = {n: s.reach(n, s.calls) for n in s.f}; up = {n: [c for c in s.f if n in s.calls[c]] for n in s.f}; s.up = {n: s.reach(n, up) for n in s.f}
        s.memo = {}; C = {x for n, d in s.f.items() if d["exported"] for x in (n, *s.down[n])}
        # What can run in the same run as n. C may call the entries in any order and keeps what they wrote, and so may a function of C.
        s.run = {}
        for n in s.f:
            x = {c for g in (n, *s.up[n]) for c in (g, *s.down[g])}; s.run[n] = x | C if x & C or any(s.f[c]["foreign"] for c in x) else x
    def opening(s, d):
        """Where the body begins: after the result type. A foreign function has none."""
        return next((i for i, w in enumerate(d["words"]) if w == "{"), len(d["words"]))
    def reach(s, n, edges):
        out, todo = [], [n]
        while todo:
            for c in edges[todo.pop(0)]:
                if c not in out: out.append(c); todo.append(c)
        return out                                                  # it holds n itself only if n can reach itself
    def type_text(s, words):
        """The declarations of all types that the words name, and that those name."""
        out, todo = {}, [w for w in words if w in s.types]
        while todo:
            t = todo.pop()
            if t not in out: out[t] = s.types[t]["words"]; todo += [w for w in out[t] if w in s.types]
        return sorted(out.items())
    def canon(s, n, end=None, name=lambda f: f):
        """The tokens of n. A local is its number in the order in which the locals appear, unless the word means more."""
        d = s.f[n]; w = d["words"]; after = d["open"]; local = d["local"]; number, out = {}, []
        for i, x in enumerate(w[:end]):
            if x in local: out.append(["local", number.setdefault(x, len(number))])
            elif x == n and i < after: out.append(x if d["exported"] or d["foreign"] else ["this"])
            else: out.append(name(x) if x in s.f and i >= after else x)
        return out
    def deep(s, n):
        """The text of n and of all that it can call, and the types of them."""
        if ("deep", n) in s.memo: return s.memo["deep", n]
        if n in s.down[n] or any(c in s.down[c] for c in s.down[n]):     # a cycle is taken as a whole, by name
            out = [n, sorted((c, s.canon(c), s.type_text(s.f[c]["words"])) for c in {n, *s.down[n]})]
        else: out = [s.canon(n, name=lambda c: ["calls", s.deep(c)]), s.type_text(s.f[n]["words"])]
        s.memo["deep", n] = sha(out); return s.memo["deep", n]
    def told(s, n):
        """The summary of n without the names of its parameters, or None where no call can go by it."""
        m = s.summary.get(n)
        if not m or m["unused"] or not m["collected"] or not m["effects_known"] or not m.get("relations_known", True): return None
        at = {p: i for i, p in enumerate(s.f[n]["parameters"])}
        def place(x):
            if isinstance(x, dict): return {k: v if k in ("place", "kind", "holds", "returns") else place(v) for k, v in x.items()}
            if isinstance(x, list): return [place(v) for v in x]
            return ["parameter", at[x]] if isinstance(x, str) and x in at else x
        return place({k: v for k, v in m.items() if k not in ("function", "definition", "at")})
    def face(s, n):
        """What a caller of n goes by, and whether that is its summary."""
        t = s.told(n); w = s.f[n]["words"]
        if s.f[n]["foreign"]: return sha(["C", s.canon(n), s.type_text(w)]), "declaration"
        if t is None: return s.deep(n), "body"
        end = s.f[n]["open"]; return sha([s.canon(n, end), s.type_text(w[:end]), t]), "summary"
    def static(s, n):
        """(digest of what the check of n goes by, {callee: how})"""
        if s.whole: return sha(sorted(s.deep(c) for c in s.f)), {c: "body" for c in s.f if c != n}
        open_ = s.by.get(n, {}).get("decided") not in ("summaries", "no calls"); how = {}; seen = {}
        for c in s.calls[n]:
            seen[c], how[c] = (s.deep(c), "body") if open_ and not s.f[c]["foreign"] else s.face(c)
        for c in list(how):
            if how[c] == "body": how.update({x: "body" if not s.f[x]["foreign"] else "declaration" for x in s.down[c] if x not in how or how[x] == "summary"})
        own = s.canon(n, name=lambda c: ["calls", seen[c]] if c in seen else c)
        return sha([own, s.type_text(s.f[n]["words"]), sorted((c, seen[c]) for c in seen if c in s.down[n] and n in s.down[c])]), how
    def around(s, n):
        """The text of all that can run in the same run as n."""
        return sha(sorted({s.deep(g) for g in s.run[n]}))
    def says(s, n, i):
        """The call at token i of n, to its closing parenthesis."""
        w = s.f[n]["words"]; j = w.index("(", i); k = 0
        while True:
            k += (w[j] == "(") - (w[j] == ")"); j += 1
            if not k: return sha(s.canon(n, j, name=lambda c: ["calls", s.deep(c)])[i:])

def generated(cc, path, contracts, headers):
    """Where the C of the library comes from: {function: its C name, lines and locals}, and the lines for a byte of the source."""
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([cc, "--contracts=" + contracts, "--emit-c-library", d + "/out", path, "--c-map", *(x for h in headers for x in ("--c-header", h))], capture_output=True, text=True)
        if r.returncode: return dict(missing=(r.stderr.splitlines() or ["no C"])[0].replace(path, "the source")), lambda n, b: None
        C = open(d + "/out.c", "rb").read(); M = [json.loads(l) for l in open(d + "/out_map.jsonl")]
    ends = [i for i, x in enumerate(C) if x == 10]; line = lambda b: bisect.bisect_left(ends, b) + 1; F, here, spans, types = {}, None, {}, {}
    for m in M:
        if "type" in m: types[m["type"]] = {k: v for k, v in m.items() if k != "type"}
        elif "function" in m: here = F.setdefault(m["function"], []); here.append(dict(c_name=m["c_name"], locals=[])); name = m["function"]
        elif "local" in m: here[-1]["locals"].append([m["local"], m["c_name"], line(m["at"])])
        else: here[-1]["lines"] = [line(m["c"][0]), line(m["c"][1] - 1)]; spans.setdefault(name, []).append((m["source"], [here[-1]["c_name"], *here[-1]["lines"]]))
    def find(n, byte):
        """The smallest piece of the C that comes from around this byte, in every C function that n became."""
        best = {}
        for (a, z), at in spans.get(n, []):
            if a <= byte < z and (at[0] not in best or z - a < best[at[0]][0]): best[at[0]] = (z - a, at)
        return [at for _, at in best.values()] or None
    return dict(sha256=sha(C), functions=F, types=types), find

def record(cc, path, contracts, files, c=None, also=None):
    u = Unit(cc, path, contracts); compiler = sha(open(cc, "rb").read())
    outside = [[f.rsplit("/", 1)[-1], sha(open(f, "rb").read())] for f in files]
    R = dict(format=2, source=sha(u.raw), compiler=compiler, contracts=contracts, outside=outside, c_compiler=also, accepted=u.accepted, trusted=TRUSTED, functions={}, rows=[])
    if not u.accepted: R["refused"] = u.said; R["record"] = sha(R); return R
    R["version"] = u.version; world = [compiler, contracts, also]; rows = R["rows"]; promises = [h for _, h in outside]
    def add(n, operation, guarantee, ground, rests, index, at, **more):
        row = dict(id=f"{n}/{index}/{operation}", function=n, operation=operation, at=at, index=index, guarantee=guarantee, ground=ground, rests_on=sha([guarantee, operation if operation not in u.f else "call", index, ground, world, rests]), **more)
        rows.append(row); return row["id"]
    R["types"] = {t: sha(d["words"]) for t, d in u.types.items()}
    weak = "runtime" if contracts == "check" else "author"; vouched = {n: [] for n in u.f}; asserts = {n: [] for n in u.f}
    lent = lambda d: any(w in ("ref", "span", "Option") for w in d["words"][:d["open"]])
    for n, d in u.f.items():
        R["functions"][n] = dict(text=sha(u.canon(n, name=lambda c: c)), deep=u.deep(n), around=u.around(n), at=d["at"], calls=u.calls[n], goes_by=[w for w in d["words"][d["open"]:] if w in u.f], called_by=[c for c in u.f if n in u.calls[c]], exported=d["exported"], foreign=d["foreign"])
        C = any(u.f[c]["foreign"] or u.f[c]["exported"] for c in u.run[n]); human = [u.around(n), promises if C else []]   # then it may rest on what C does
        if d["foreign"]: vouched[n].append(add(n, "extern", "boundary", "author", [u.canon(n), u.type_text(d["words"]), promises], 0, d["at"], says=sha(u.canon(n)), claim="the function of C keeps its declaration, for every call that the declaration allows", outside=True))
        if d["exported"] and lent(d): vouched[n].append(add(n, "export", "boundary", "external", [u.canon(n, d["open"]), u.type_text(d["words"][:d["open"]]), promises], 0, d["at"], says=sha(u.canon(n, d["open"])), claim="C gives storage that is alive, initialized, long enough and not used by others during the call", outside=True))
        for o in d["rows"]:
            if o["unchecked"]: vouched[n].append(add(n, "unchecked " + o["operation"], "access", "author", human, o["index"], o["at"], says=u.says(n, o["index"]), from_c=C, claim="the author vouches that the target is alive and right"))
            if o["operation"] == "assert": asserts[n].append(add(n, "assert", "stop", weak, human, o["index"], o["at"], says=u.says(n, o["index"]), from_c=C, claim="it never fails" + ("; if it does, the program stops here" if contracts == "check" else "; if it does, nothing holds any more")))
    for n, d in u.f.items():
        if d["foreign"]: continue
        rests, how = u.static(n); held = promises if any(u.f[c]["foreign"] or u.f[c]["exported"] for c in u.run[n]) else []; below = {n, *how, *u.down[n]}
        needs = sorted([a for c in u.run[n] for a in vouched[c]] + [a for c in (u.run[n] if contracts == "assume" else below) for a in asserts[c]]); domain = dict(signature=" ".join(d["words"][:d["open"]]), premises=u.told(n)["premises"] if u.told(n) else "unknown", holds=u.told(n)["holds"] if u.told(n) else "unknown")   # what the audit tells of a function that no call can go by is not used
        types = [t for t, _ in u.type_text(d["words"])]; depends = dict(functions=how, types=types, outside=bool(outside))
        given = dict(premises=needs, depends=depends)
        for o in d["rows"]:
            if o["operation"] == "loop": add(n, "loop", "stop", "unverified", [u.deep(n), held], o["index"], o["at"], claim="it ends, for every input that the signature allows", premises=[x for x in needs], depends=dict(functions={c: "body" for c in u.down[n]}, types=types, outside=bool(outside)))
            elif not o["unchecked"] and o["operation"] != "assert": add(n, o["operation"], o["guarantee"], "static", rests, o["index"], o["at"], claim="a call gives what the function wants" if o["operation"] in u.f else None, **given)
        add(n, "every value", "access", "static", rests, -1, d["at"], claim="it is used only while it is there", **given)
        add(n, "every owner", "release", "static", rests, -2, d["at"], claim="it is ended or handed on once, on every way out", **given)
        under = dict(premises=needs, depends=dict(functions={c: "body" for c in u.down[n]}, types=types, outside=bool(outside)))
        if n in u.down[n]: add(n, "recursion", "stop", "unverified", [u.deep(n), held], -3, d["at"], claim="it ends, for every input that the signature allows", **under)
        add(n, "result", "answer", "unverified", [u.deep(n), held], -4, d["at"], claim="it does what is wanted, for every input that the signature allows", **under)
    for r in rows:
        r.setdefault("premises", [] if r.get("outside") else sorted(x for c in u.run[r["function"]] for x in vouched[c] + asserts[c] if x != r["id"]))
        if r.get("outside"): r["depends"] = dict(functions={}, types=[t for t, _ in u.type_text(u.f[r["function"]]["words"])], outside=bool(outside)); continue
        r.setdefault("depends", dict(functions={c: "body" for c in u.run[r["function"]]}, types=sorted(u.types), outside=bool(outside)))
    T = {r["id"]: r for r in rows}
    for r in rows: r["pin"] = sha([r["rests_on"], follows(R, T, r)])
    for r in rows: r["depends"]["functions"] = dict(sorted(r["depends"]["functions"].items()))
    if c is not None:
        R["c"], find = generated(cc, path, contracts, c); start = {(n, o["index"]): o["byte"] for n, d in u.f.items() for o in d["rows"]}
        for r in rows:
            b = start.get((r["function"], r["index"]))
            if b is not None and (x := find(r["function"], b)): r["c"] = x
            elif b is None and r["function"] in R["c"].get("functions", {}): r["c"] = [[f["c_name"], *f["lines"]] for f in R["c"]["functions"][r["function"]] if "lines" in f]
    R["limits"] = ["a premise is named for every row that it could bear on, also where the proof does not need it", "`unverified` means that nobody has shown it"]
    R["record"] = sha(R); return R

def follows(R, rows, r, name=lambda f: f):
    """What `rests_on` cannot tell, for it knows no name: the functions that r goes by, one for each call, and its premises."""
    return [[name(c) for c in R["functions"][r["function"]]["goes_by"]] if not r.get("outside") else [],
            sorted([str(name(rows[p]["function"])), rows[p]["operation"], rows[p]["ground"], rows[p]["says"]] for p in r["premises"])]

def load(path):
    R = json.load(open(path)); d = R.pop("record", None)
    if R.get("format") != 2 or d != sha(R): fail("the old record was changed, or has another form")
    R["record"] = d; return R

def diff(O, N):
    """Gives every row of N an `after`: continues, reestablished, expired or unknown, and `because`."""
    fo, fn = O["functions"], N["functions"]; was = {n: n for n in fn if n in fo}; spare = {}
    for n in fo:
        if n not in fn: spare.setdefault(fo[n]["deep"], []).append(n)
    for n in fn:                                                    # the same text under another name
        m = spare.get(fn[n]["deep"], [])
        if n not in was and len(m) == 1: was[n] = m[0]
    world = [x for x, a in (("the compiler", "compiler"), ("--contracts", "contracts"), ("the C compiler", "c_compiler"), ("what C promises", "outside")) if (sorted(h for _, h in O[a]) != sorted(h for _, h in N[a]) if a == "outside" else O[a] != N[a])]
    changed = [n for n in fn if n not in was or fn[n]["text"] != fo[was[n]]["text"] and was[n] == n]; gone = [n for n in fo if n not in was.values()]
    types = sorted(t for t in {*O.get("types", {}), *N.get("types", {})} if O.get("types", {}).get(t) != N.get("types", {}).get(t))
    out = dict(old=O["record"], new=N["record"], accepted=N["accepted"], world=world, changed=changed, renamed={n: m for n, m in was.items() if n != m}, gone=gone, types=types, rows=N["rows"], lost=[])
    if not N["accepted"]: out["refused"] = N["refused"]; out["lost"] = [dict(r, after="unknown", because=["the new version is refused"]) for r in O["rows"]]; return out
    old = {(r["function"], r["index"], r["guarantee"], r["ground"]): r for r in O["rows"]}; now = {r["id"]: r for r in N["rows"]}; then = {r["id"]: r for r in O["rows"]}
    texts = {m: fo[m]["deep"] for m in fo}
    def is_(n):
        """The old function that n is, by its name or else by its text, or None. A name that has the text of another one is that one."""
        m = was.get(n); twins = [x for x in texts if texts[x] == fn[n]["deep"]]
        return m if m and (m in twins or not twins) else twins[0] if len(twins) == 1 else None
    same_as = {n: is_(n) for n in fn}; by = lambda r, o: follows(N, now, r, lambda f: same_as[f] or "a new one") == follows(O, then, o)
    def why(r):
        n = r["function"]; d = r["depends"]["functions"]
        near = [f"{c}: its text changed" for c in changed if c == n] or [f"{c}: {'below' if c in fn[n]['calls'] else 'above' if c in fn[n]['called_by'] else 'further off'}, and its text changed" for c in changed if c in d]
        return near + [f"{t}: this type changed" for t in types if t in r["depends"]["types"]] + world + ([f"{c}: it is gone" for c in gone] if not near else [])
    for r in N["rows"]:
        o = old.get((was.get(r["function"]), r["index"], r["guarantee"], r["ground"])); same = o is not None and o["rests_on"] == r["rests_on"] and by(r, o); human = r["ground"] in HUMAN or r["ground"] == "runtime"
        if (r.get("outside") or r.get("from_c")) and not (O["outside"] and N["outside"]): r["after"], r["because"] = "unknown", ["what C promises is not given for both versions"]
        elif same: r["after"], r["because"] = "continues", []
        elif not human: r["after"], r["because"] = "reestablished", why(r) or ["it goes by another function, or by other premises"]
        else: r["after"], r["because"] = ("expired" if r["function"] in was else "unknown"), why(r) or ["it was not there, or nobody has looked at it"]
    # An assert that is evaluated holds wherever the program goes on. What a person answers for does not. Premises may wait for each other.
    moved = True
    while moved:
        moved = False
        for r in N["rows"]:
            bad = [p for p in r["premises"] if now[p]["ground"] in HUMAN and now[p]["after"] != "continues"]; a = r["after"]
            if bad: r["waits_for"] = bad; r["after"] = a if a in ("unknown", "expired") else "unknown" if all(now[p]["after"] == "unknown" for p in bad) else "expired"; moved |= a != r["after"]
    kept = {(was.get(r["function"]), r["index"], r["guarantee"], r["ground"]) for r in N["rows"]}
    out["lost"] = [dict(r, after="expired", because=["it is not in the new version"]) for k, r in old.items() if k not in kept or was.get(k[0]) is None and k[0] not in was.values()]
    return out

def proofs(O, D, N, path):
    """A proof from elsewhere holds on only if it is the same proof, and every line that it names still is what it was made for."""
    now = {r["id"]: r for r in N["rows"]}; was = {r["pin"] for r in O["rows"]}; out = []
    for p in json.load(open(path)):
        on = lambda r, x: r["after"] == "continues" if x["pin"] in was and r["pin"] != x["pin"] else r["pin"] == x["pin"] and not r.get("waits_for")
        late = [x["id"] for x in p["of"] if not N["accepted"] or x["id"] not in now or not on(now[x["id"]], x)]; lost = []
        for f in p.get("files", []):
            try: same = sha(open(os.path.join(os.path.dirname(os.path.abspath(path)), f["path"]), "rb").read()) == f["sha256"]
            except OSError: same = False
            if not same: lost.append(f["path"])
        out.append(dict(name=p["name"], after="expired" if late or lost or not p["of"] else "continues" if p.get("files") else "unknown", late=late, other_proof=lost, because=[] if p.get("files") else ["no file of the proof is pinned, so nobody can tell whether it is the same proof"]))
    return out

def show(D, N):
    P = lambda *x: print(*x); rows = D["rows"]; now = {r["id"]: r for r in rows}
    count = {k: sum(r["after"] == k for r in rows) for k in ("continues", "reestablished", "expired", "unknown")} if D["accepted"] else None
    P("読む所"); k = 0
    if not D["accepted"]:
        P("  1. 新しい版は断られました。どの根拠についても、続くとは言えません。"); [P("     " + l) for l in D["refused"]]; return
    for w in D["world"]: k += 1; P(f"  {k}. 変わった物：{w}")
    for t in D["types"]: k += 1; P(f"  {k}. 変わった型：{t}")
    for n in D["changed"]: k += 1; P(f"  {k}. 変わった関数：{n} ({N['functions'][n]['at']})")
    roots = [r for r in rows if r["after"] in ("expired", "unknown") and r["ground"] != "static"]
    dist = lambda r: 0 if r["function"] in D["changed"] else 1 if any(c in D["changed"] for c in N["functions"][r["function"]]["calls"] + N["functions"][r["function"]]["called_by"]) else 2
    near = lambda r: (dist(r), r["function"], r["index"]); SAY = {"boundary": "Cとの約束", "access": "作者が引き受けた参照", "stop": "止まらない事、終わる事"}
    for r in sorted((r for r in roots if r["guarantee"] != "answer"), key=near):
        k += 1; w = sum(r["id"] in x.get("waits_for", []) for x in rows); why = "; ".join(r["because"] + ["waits for " + x for x in r.get("waits_for", [])])
        P(f"  {k}. [{r['after']}] {SAY[r['guarantee']]}：{r['function']} {r['at']} {r['operation']}（{r['claim']}）"); P(f"       理由：{why}" + (f"。ほかの {w} 行が、これを待つ" if w else ""))
    say = lambda R: "、".join(f"{r['function']} ({r['at']})" for r in R)
    answers = sorted((r for r in roots if r["guarantee"] == "answer"), key=near)
    for text, R in (("答えの正しさを読み直す関数。文が変わった物", [r for r in answers if r["function"] in D["changed"]]), ("同じく、自分の文は同じで、下の関数か約束が変わった物", [r for r in answers if r["function"] not in D["changed"]])):
        if R: k += 1; P(f"  {k}. {text}：{say(R)}")
    if not k: P("  なし")
    P("\n数  " + "、".join(f"{a} {b}" for a, b in count.items()) + f"、無くなった行 {len(D['lost'])}")
    for p in D.get("proofs", []): P(f"証明 {p['name']}：{p['after']}" + "".join(f"（{t}：{', '.join(x)}）" for t, x in (("行が変わった", p["late"]), ("証明の中身が変わった", p["other_proof"]), ("理由", p["because"])) if x))
    P("信用しているだけの物：" + "; ".join(N["trusted"]))

def main():
    a = argparse.ArgumentParser(); a.add_argument("what", choices=["record", "diff", "pin"]); a.add_argument("x", nargs="+")
    a.add_argument("--contracts", choices=["check", "assume"], default="check"); a.add_argument("--contract", action="append", default=[]); a.add_argument("--proof", action="append", default=[], help="a file of the proof, next to PROOFS.json"); a.add_argument("--cc", help="the C compiler with its options; its version is recorded"); a.add_argument("--proofs"); a.add_argument("--json", action="store_true"); a.add_argument("--c", action="store_true", help="tell also where each row is in the generated C"); a.add_argument("--c-header", action="append", default=[]); g = a.parse_args()
    also = g.cc and [g.cc, subprocess.run([g.cc.split()[0], "--version"], capture_output=True, text=True, check=True).stdout]
    if g.what == "record": print(json.dumps(record(*g.x, g.contracts, g.contract, g.c_header if g.c else None, also), indent=1, ensure_ascii=False)); return
    if g.what == "pin":
        R = load(g.x[0]); of = [dict(id=r["id"], pin=r["pin"]) for r in R["rows"] if r["function"] == g.x[1] and r["guarantee"] == g.x[2]]
        print(json.dumps(dict(name="/".join(g.x[1:]), files=[dict(path=os.path.basename(f), sha256=sha(open(f, "rb").read())) for f in g.proof], of=of), indent=1)); return
    O = load(g.x[0])
    if not O["accepted"]: fail("the old version was refused: it has no grounds")
    N = record(g.x[1], g.x[2], g.contracts, g.contract, g.c_header if g.c else None, also); D = diff(O, N)
    if g.proofs: D["proofs"] = proofs(O, D, N, g.proofs)
    print(json.dumps(D, indent=1, ensure_ascii=False)) if g.json else show(D, N)
if __name__ == "__main__": main()
