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
import argparse, bisect, collections, hashlib, json, os, re, subprocess, sys, tempfile
HUMAN = ("external", "author", "unverified")
TRUSTED = ["the compiler, the C compiler, the C library and the machine are right",
           "the stack and the time suffice; memory that is not there is told by None", "C calls through the generated header"]
def sha(x): return hashlib.sha256(x if isinstance(x, bytes) else json.dumps(x, sort_keys=True).encode()).hexdigest()
def fail(text): sys.exit("assurance: " + text)

WORD = re.compile(r"//[^\n]*|\s+|[A-Za-z_]\w*|\d\w*|<<%?|>>|&&|\|\||=>|::|->|==|!=|<=|>=|[-+*]%|.", re.S)
def parts(text):
    """{name: its words} of all that a source declares, by the text alone, for a source that the compiler refuses. None where that is not clear."""
    out, now, k = {}, [], 0
    for m in WORD.finditer(text):
        x = m[0]
        if x.isspace() or x.startswith("//"): continue
        now.append(x); k += (x in "({") - (x in ")}")
        if k < 0: return None
        if not k and x in ";}":
            at = next((i for i, w in enumerate(now) if w in ("fn", "struct", "sum", "type")), None)
            if at is None or at + 1 >= len(now) or now[at + 1] in out: return None
            out[now[at + 1]] = now; now = []
    return None if now or k else out

class Unit:
    """What the compiler told of one source, and the digests of its parts."""
    def __init__(s, cc, path, contracts):
        s.raw = open(path, "rb").read(); s.evaluated = contracts == "check"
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
        s.memo = {}; shape = {t: s.shape(t, {}) for t in s.types}; seen = list(shape.values())
        # A type is told by its shape and not by its name, unless another one has the same shape or C knows the name.
        s.kind = {t: ["type", x] if seen.count(x) == 1 and not s.types[t].get("foreign") else ["type", x, t] for t, x in shape.items()}; C = {x for n, d in s.f.items() if d["exported"] for x in (n, *s.down[n])}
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
    def shape(s, t, above):
        if t in above: return ["above", len(above) - above[t]]
        above = {**above, t: len(above)}; return sha([s.shape(w, above) if w in s.types else w for w in s.types[t]["words"]])
    def type_text(s, words):
        """The declarations of all types that the words name, and that those name."""
        out, todo = {}, [w for w in words if w in s.types]
        while todo:
            t = todo.pop()
            if t not in out: out[t] = s.types[t]["words"]; todo += [w for w in out[t] if w in s.types]
        return sorted([s.kind[t], [s.kind[w] if w in s.types else w for w in x if w != t]] for t, x in out.items())
    def inside(s, n):
        """{type: whether n can put something into it} for the types whose parts n names itself. In doubt it names it, and puts something into it."""
        d = s.f[n]; w = d["words"]; out = {}; puts = any(re.search("write|store|replace|swap|exclusive|copy|ptr", x) for x in w)
        for t, x in s.types.items():
            parts = {y for y in x["words"] if y[0].isalpha() or y[0] == "_"} - set(s.types) - s.PLAIN; body = range(d["open"], len(w))
            made = any(w[i] == t and w[i - 1] != "let" or "sum" in x["words"][:3] and w[i] in parts for i in body); part = any(w[i - 1] == "@" and w[i] in parts for i in body)
            if made or part or any(w[i] == t for i in body): out[t] = made or puts
        return out
    def named(s, words):
        """The names of all types that the words need."""
        out, todo = set(), [w for w in words if w in s.types]
        while todo:
            t = todo.pop()
            if t not in out: out.add(t); todo += [w for w in s.types[t]["words"] if w in s.types]
        return sorted(out)
    def canon(s, n, end=None, name=lambda f: f):
        """The tokens of n. A local is its number in the order in which the locals appear, unless the word means more."""
        d = s.f[n]; w = d["words"]; after = d["open"]; local = d["local"]; number, out = {}, []
        for i, x in enumerate(w[:end]):
            if x in local: out.append(["local", number.setdefault(x, len(number))])
            elif x in s.types: out.append(s.kind[x])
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
    def close(s, w, i):
        """One past the bracket that closes the one at i."""
        k = 0
        while True:
            k += (w[i] in "({") - (w[i] in ")}"); i += 1
            if not k: return i
    def flow(s, n):
        """(conditions, {local: where its value comes from}, [(call, its arguments)]) of n as ranges of tokens, or None if it is not known.
        It knows only names for values that nothing writes later: a local that is lent gives no answer."""
        if ("flow", n) in s.memo: return s.memo["flow", n]
        d = s.f[n]; w = d["words"]; here = {b for b in d["locals"]}; conditions, source, calls = [], {}, []; known = True
        add = lambda x, a, z: source.setdefault(x, []).append((a, z)); brackets = []
        for i in range(d["open"], len(w)):
            x = w[i]; after = w[i + 1] if i + 1 < len(w) else ""
            if x in ("if", "assert") and after == "(": conditions.append((i + 2, s.close(w, i + 1) - 1))
            elif x == "match": conditions.append((i + 1, next(j for j in range(i, len(w)) if w[j] == "{")))
            elif x == "let":
                j = i
                while w[j] != "=": j += 1
                z = j; k = 0
                while k or w[z] != ";": k += (w[z] in "({") - (w[z] in ")}"); z += 1
                for q in range(i, j):
                    if d["tokens"][q][0] in here: add(w[q], j + 1, z)
            elif x == "loop" and after == "(":
                z = s.close(w, s.close(w, i + 1)); conditions.append((i + 2, z))      # every round can change every one of them
                for q in range(i, s.close(w, i + 1)):
                    if d["tokens"][q][0] in here: add(w[q], i + 2, z)
            elif x == "|" and i + 2 < len(w) and w[i + 2] == "|" and d["tokens"][i + 1][0] in here: source.setdefault(after, []).append(None)   # a view of memory
            elif x in s.f and after == "(":
                z = s.close(w, i + 1); args, k, a = [], 0, i + 2
                for j in range(i + 2, z):
                    k += (w[j] in "({") - (w[j] in ")}")
                    if j == z - 1 or w[j] == "," and not k:
                        if j > a: args.append((a, j))
                        a = j + 1
                calls.append((x, i, args))
            if x.startswith("loan_") and after == "(" and w[i + 2] in w: source.setdefault(w[i + 2], []).append(None)
        for i in range(d["open"], len(w)):                              # the value of an arm of a match comes from what is matched
            if d["tokens"][i][0] in here and w[i] not in source: source[w[i]] = [(a, z) for a, z in conditions]
        s.memo["flow", n] = conditions, source, calls; return s.memo["flow", n]
    PLAIN = set("( ) { } , ; = < > <= >= == != + - * / % << >> ! && || => :: if else let match return break continue loop assert true false unit _ "
                "u8 u16 u32 u64 usize i8 i16 i32 i64 isize m8 m16 m32 m64 bool".split())
    def stops(s, n):
        """Whether a call of n may not come back. Where it did not in the old version, nobody looked at what follows. Under assume an assert
        ends nothing: all that were there before had to be true for every row."""
        return any(s.f[c]["foreign"] or c in s.down[c] or "loop" in s.f[c]["words"] or s.evaluated and "assert" in s.f[c]["words"] for c in (n, *s.down[n]))
    def values(s, n):
        """Whether n gets plain values only. Then all that it does is told by its text and them, for no memory outlives it."""
        w = s.f[n]["words"]; h = w[w.index("fn") + 2:s.f[n]["open"]]; h += [x for t in s.named(h) for x in s.types[t]["words"]]
        return not {"ref", "span", "ptr", "HeapArray", "HeapPrefix", "Allocation", "Storage", "LifetimeDomain", "DomainParam", "extern", "Array"} & set(h)
    def reaches(s, n, i, again=False):
        """(functions above with their text, functions whose result or stop counts) for the condition of the assert at token i of n. With
        the same of both, every value that gets there in the new version got there in the old one. None if memory counts as well. `again`: a function
        of these can run more than once before, and then what comes after the way there in the text counts too."""
        chain = list(dict.fromkeys([n, *s.up[n]])); wanted = {g: set() for g in chain}; ways = [c for g in chain for c, *_ in s.flow(g)[2] if c in chain]; again |= len(ways) > len(set(ways)); bodies = set(); w = s.f[n]["words"]; seen = set(); todo = []
        for g in chain:
            conditions, source, calls = s.flow(g); W = s.f[g]["words"]; to = [s.close(W, at + 1) for c, at, args in calls if c in chain] + ([s.close(w, i + 1)] if g == n else [])
            last = len(W) if again or g in s.down[g] or "loop" in W else max(to)   # what comes after the last way there tells nothing of it
            todo += [(g, r) for r in conditions if r[0] < last] + [(g, (at, s.close(W, at + 1))) for c, at, args in calls if at < last and c not in chain and s.stops(c)]
        todo.append((n, (i + 2, s.close(w, i + 1) - 1))); given = {g for g in chain if s.f[g]["exported"]}   # C promises also when it calls them, and whether
        while todo:
            g, (a, z) = todo.pop()
            if (g, a, z) in seen: continue
            seen.add((g, a, z)); d = s.f[g]; conditions, source, calls = s.flow(g)
            for q in range(a, z):
                x = d["words"][q]
                if x in s.f and d["words"][q + 1] == "(": bodies.add(x)
                elif x in d["parameters"] or x in source:
                    if None in source.get(x, []): return None
                    todo += [(g, y) for y in source.get(x, [])]
                    if x in d["parameters"] and x not in wanted[g]:
                        wanted[g].add(x); p = d["parameters"].index(x)
                        for h in chain: todo += [(h, args[p]) for c, at, args in s.flow(h)[2] if c == g]
                elif x not in s.PLAIN and not x[0].isdigit(): return None
        if any(not s.values(b) for b in bodies): return None
        if any(s.f[y]["foreign"] for x in bodies for y in (x, *s.down[x])):    # what C promises may speak of all calls of its functions
            if not again: return s.reaches(n, i, True)
            bodies |= {g for g in s.run[n] if any(s.f[y]["foreign"] for y in (g, *s.down[g])) and g not in chain}
        given |= {c for x in bodies for c in (x, *s.down[x]) if s.f[c]["foreign"]}
        return chain, sorted(bodies), given
    def relies(s, n, i):
        """What the assert at token i of n goes by: a digest without names, the functions that are named, and those that C promises for."""
        r = s.reaches(n, i)
        if r is None: return s.around(n), None, {c for c in s.run[n] if s.f[c]["foreign"] or s.f[c]["exported"]}
        chain, bodies, given = r; nameless = lambda g: [s.canon(g, name=lambda c: "a call"), s.type_text(s.f[g]["words"])]
        return sha([nameless(n), sorted(sha(nameless(g)) for g in chain), sorted(s.deep(b) for b in bodies)]), dict(above=chain, bodies=bodies), given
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
    R = dict(format=5, source=sha(u.raw), compiler=compiler, contracts=contracts, outside=outside, c_compiler=also, accepted=u.accepted, trusted=TRUSTED, functions={}, rows=[])
    p = parts(u.raw.decode(errors="replace"))
    if not u.accepted: R["refused"] = u.said; R["parts"] = p; R["record"] = sha(R); return R
    R["words"] = {x: sha(w) for x, w in p.items()} if p and not u.whole and p == {d["name"]: d["words"] for d in (*u.types.values(), *u.f.values())} else None     # only where the small reader sees what the compiler sees
    R["version"] = u.version; world = [compiler, contracts, also]; rows = R["rows"]
    # A line `NAME: ...` of a contract is for that function and for others that it names. All other lines are for everybody.
    R["promised"] = P = {n: [] for n in ("", *u.f)}
    for f in files:
        for line in open(f, "rb").read().decode(errors="replace").splitlines():
            m = re.match(r"(\w+):", line); to = {x for x in re.findall(r"\w+", line) if x in u.f} if m and m[1] in u.f else {""}
            for x in to: P[x].append(line)
    for x in P: P[x] = sha(P[x]) if P[x] else None
    promised = lambda names: [bool(files), P[""], sorted([x, P[x]] for x in names)] if names else []
    def add(n, operation, guarantee, ground, rests, index, at, **more):
        row = dict(id=f"{n}/{index}/{operation}", function=n, operation=operation, at=at, index=index, guarantee=guarantee, ground=ground, rests_on=sha([guarantee, operation if operation not in u.f else "call", index, ground, world, rests]), **more)
        rows.append(row); return row["id"]
    R["types"] = {t: sha(u.type_text([t])) for t in u.types}
    weak = "runtime" if contracts == "check" else "author"; vouched = {n: [] for n in u.f}; asserts = {n: [] for n in u.f}
    lent = lambda d: any(w in ("ref", "span", "Option") for w in d["words"][:d["open"]])
    for n, d in u.f.items():
        R["functions"][n] = dict(text=sha(u.canon(n, name=lambda c: c)), deep=u.deep(n), around=u.around(n), at=d["at"], calls=u.calls[n], goes_by=[w for w in d["words"][d["open"]:] if w in u.f], called_by=[c for c in u.f if n in u.calls[c]], exported=d["exported"], foreign=d["foreign"])
        C = {c for c in u.run[n] if u.f[c]["foreign"] or u.f[c]["exported"]}; raw = u.named(d["words"][:d["open"]])   # C knows the names of these types
        if d["foreign"]: vouched[n].append(add(n, "extern", "boundary", "author", [u.canon(n), u.type_text(d["words"]), raw, promised([n])], 0, d["at"], says=sha(u.canon(n)), claim="the function of C keeps its declaration, for every call that the declaration allows", outside=True))
        if d["exported"] and lent(d): vouched[n].append(add(n, "export", "boundary", "external", [u.canon(n, d["open"]), u.type_text(d["words"][:d["open"]]), raw, promised([n])], 0, d["at"], says=sha(u.canon(n, d["open"])), claim="C gives storage that is alive, initialized, long enough and not used by others during the call", outside=True))
        for o in d["rows"]:
            if o["unchecked"]: vouched[n].append(add(n, "unchecked " + o["operation"], "access", "author", [u.around(n), promised(C)], o["index"], o["at"], says=u.says(n, o["index"]), from_c=bool(C), claim="the author vouches that the target is alive and right"))
            if o["operation"] == "assert":
                digest, by, C = u.relies(n, o["index"]); asserts[n].append(add(n, "assert", "stop", weak, [digest, promised(C)], o["index"], o["at"], by=by, says=u.says(n, o["index"]), from_c=bool(C), claim="it never fails" + ("; if it does, the program stops here" if contracts == "check" else "; if it does, nothing holds any more")))
    for n, d in u.f.items():
        if d["foreign"]: continue
        rests, how = u.static(n); held = promised([c for c in u.down[n] if u.f[c]["foreign"]]); below = {n, *how, *u.down[n]}
        needs = sorted([a for c in u.run[n] for a in vouched[c]] + [a for c in (u.run[n] if contracts == "assume" else below) for a in asserts[c]]); domain = dict(signature=" ".join(d["words"][:d["open"]]), premises=u.told(n)["premises"] if u.told(n) else "unknown", holds=u.told(n)["holds"] if u.told(n) else "unknown")   # what the audit tells of a function that no call can go by is not used
        types = u.named(d["words"]); depends = dict(functions=how, types=types, outside=bool(outside))
        given = dict(premises=needs, depends=depends)
        for o in d["rows"]:
            if o["operation"] == "loop": add(n, "loop", "stop", "unverified", [u.deep(n), held], o["index"], o["at"], claim="it ends, for every input that the signature allows", premises=[x for x in needs], depends=dict(functions={c: "body" for c in u.down[n]}, types=types, outside=bool(outside)))
            elif not o["unchecked"] and o["operation"] != "assert": add(n, o["operation"], o["guarantee"], "static", rests, o["index"], o["at"], claim="a call gives what the function wants, if the callers give what the types say" if o["operation"] in u.f else "it is right here, if the callers give what the types say", **given)
        add(n, "every value", "access", "static", rests, -1, d["at"], claim="it is used only while it is there, if the callers give what the types say", **given)
        add(n, "every owner", "release", "static", rests, -2, d["at"], claim="it is ended or handed on once, on every way out, if the callers give what the types say", **given)
        under = dict(premises=needs, depends=dict(functions={c: "body" for c in u.down[n]}, types=types, outside=bool(outside)))
        if n in u.down[n]: add(n, "recursion", "stop", "unverified", [u.deep(n), held], -3, d["at"], claim="it ends, for every input that the signature allows", **under)
        add(n, "result", "answer", "unverified", [u.deep(n), held], -4, d["at"], claim="it does what is wanted, for every input that the signature allows", **under)
    for r in rows:
        n = r["function"]; by = r.get("by"); near = [] if r.get("outside") else u.run[n] if r["operation"].startswith("unchecked ") or r["operation"] == "assert" and not by else {y for x in ([*by["above"], *by["bodies"]] if by else [n]) for y in (x, *(u.down[x] if not by or x in by["bodies"] else []))}
        r["relies"] = sorted(x for c in near for x in vouched[c] + (asserts[c] if contracts == "check" else []) if x != r["id"]) + ([] if r.get("outside") or contracts == "check" else sorted(x for c in u.run[n] for x in asserts[c] if x != r["id"]))
        r.setdefault("premises", [] if r.get("outside") else sorted(x for c in u.run[r["function"]] for x in vouched[c] + asserts[c] if x != r["id"]))
        if r.get("outside"): r["depends"] = dict(functions={}, types=u.named(u.f[r["function"]]["words"]), outside=bool(outside)); continue
        r.setdefault("depends", dict(functions={c: "body" for c in u.run[r["function"]]}, types=sorted(u.types), outside=bool(outside)))
    # What the parts of a type mean is told by the functions that put something into them. An answer goes by it for the types that it looks into.
    # What they put in may come from any function that can run with them: from one that hands it down, or from one that gave it to C before.
    into = {n: u.inside(n) for n in u.f}; near = {t: {c for n in u.f if into[n].get(t) for c in u.run[n]} for t in u.types}; R["means"] = {t: {n: sha([u.deep(n), promised(sorted(c for c in (n, *u.down[n]) if u.f[c]["foreign"] or c == n and u.f[c]["exported"]))]) for n in u.f if n in near[t]} for t in u.types}
    for r in rows:
        if r["guarantee"] == "answer": r["looks_into"] = sorted({t for c in (r["function"], *u.down[r["function"]]) for t in into[c]})
    T = {r["id"]: r for r in rows}
    for r in rows: r["pin"] = sha([r["rests_on"], follows(R, T, r), sorted([R["types"][t], sorted(R["means"][t].values())] for t in r.get("looks_into", []))])
    for r in rows: r["depends"]["functions"] = dict(sorted(r["depends"]["functions"].items()))
    if c is not None:
        R["c"], find = generated(cc, path, contracts, c); start = {(n, o["index"]): o["byte"] for n, d in u.f.items() for o in d["rows"]}
        for r in rows:
            b = start.get((r["function"], r["index"]))
            if b is not None and (x := find(r["function"], b)): r["c"] = x
            elif b is None and r["function"] in R["c"].get("functions", {}): r["c"] = [[f["c_name"], *f["lines"]] for f in R["c"]["functions"][r["function"]] if "lines" in f]
    R["limits"] = ["a line `NAME: ...` of a contract is read as true for every single call of that function; an order of calls cannot be told", "a premise is named for every row that it could bear on, also where the proof does not need it", "`unverified` means that nobody has shown it"]
    R["record"] = sha(R); return R

def follows(R, rows, r, name=lambda f: f):
    """What `rests_on` cannot tell, for it knows no name: the functions that r goes by, one for each call, and its premises."""
    F = R["functions"]; by = r.get("by") or dict(above=[r["function"]] if not r.get("outside") else [], bodies=[])
    return [sorted([str(name(g)), [name(c) for c in F[g]["goes_by"]]] for g in by["above"]), sorted(str(name(b)) for b in by["bodies"]),
            sorted([str(name(rows[p]["function"])), rows[p]["operation"], rows[p]["ground"], rows[p]["says"]] for p in r["relies"])]

def load(path):
    R = json.load(open(path)); d = R.pop("record", None)
    if R.get("format") != 5 or d != sha(R): fail("the old record was changed, or has another form")
    R["record"] = d; return R

def untouched(O, N):
    """The rows of O for a new version that is refused. Nobody checked it, so nothing is shown again. A row of O continues only where all that it can go by is
    there word for word: the names of the new text are followed from its function down, and for an assert also from all above it. In doubt it is unknown."""
    P = N.get("parts"); S = O.get("words"); rows = [dict(r, after="unknown", because=["the new version is refused, and something that this goes by may be another one there"]) for r in O["rows"]]
    if not P or not S or O["contracts"] != "check" or any(O[a] != N[a] for a in ("compiler", "contracts", "c_compiler")) or sorted(h for _, h in O["outside"]) != sorted(h for _, h in N["outside"]): return rows
    same = {x for x in P if x in S and sha(P[x]) == S[x]}; names = {x: {w for w in P[x] if w in P} for x in P}
    def all_same(todo):
        todo, seen = list(todo), set()
        while todo:
            x = todo.pop()
            if x not in same: return False
            if x not in seen: seen.add(x); todo += names[x]
        return True
    F = O["functions"]; C = {n for n in F if F[n]["foreign"]}
    def reaches(x):
        todo, seen = [x], set()
        while todo:
            y = todo.pop()
            if y not in seen: seen.add(y); todo += names[y]
        return seen
    others = set().union(*(reaches(x) for x in P if x not in same))                        # all that the changed and the new parts have to do with
    for r in rows:
        by = r.get("by"); n = r["function"]
        if r["operation"] == "assert" or r["operation"].startswith("unchecked "):        # these go by who calls them, and by memory
            ok = bool(by) and all_same([n, *by["above"], *by["bodies"]]) and not others & {n, *by["above"]} and not (r["from_c"] and others & C)
        else: ok = all_same([n])
        if r.get("outside") or r.get("from_c"): ok = ok and bool(O["outside"])
        if ok and r["guarantee"] == "answer": ok = not r["looks_into"]
        if ok: r["after"], r["because"] = "same behaviour" if r["guarantee"] == "answer" else "continues", []
    at = {r["id"]: r for r in rows}; moved = True
    while moved:
        moved = False
        for r in rows:
            bad = [p for p in r["relies"] if at[p]["ground"] in HUMAN and at[p]["after"] not in ("continues", "same behaviour")]
            if bad and r["after"] != "unknown": r["after"], r["because"], r["waits_for"], moved = "unknown", ["what a person answers for, and this relies on, may not hold there"], bad, True
    return rows

def diff(O, N):
    """Gives every row of N an `after`: continues, reestablished, expired or unknown, and `because`. The answer of a function never continues. The most
    that can be said of it is `same behaviour`: the same result for the same input. Whether the input means the same nobody has looked at."""
    fo, fn = O["functions"], N["functions"]; was = {n: n for n in fn if n in fo}; spare = {}
    for n in fo:
        if n not in fn: spare.setdefault(fo[n]["deep"], []).append(n)
    for n in fn:                                                    # the same text under another name
        m = spare.get(fn[n]["deep"], [])
        if n not in was and len(m) == 1: was[n] = m[0]
    world = [x for x, a in (("the compiler", "compiler"), ("--contracts", "contracts"), ("the C compiler", "c_compiler"), ("what C promises", "outside")) if (sorted(h for _, h in O[a]) != sorted(h for _, h in N[a]) if a == "outside" else O[a] != N[a])]
    changed = [n for n in fn if n not in was or fn[n]["text"] != fo[was[n]]["text"] and was[n] == n]; gone = [n for n in fo if n not in was.values()]
    fresh = {d for t, d in N.get("types", {}).items() if t not in O.get("types", {})}; stale = {d for t, d in O.get("types", {}).items() if t not in N.get("types", {})}
    types = sorted(t for t in {*O.get("types", {}), *N.get("types", {})} if O.get("types", {}).get(t) != N.get("types", {}).get(t) and (O.get("types", {}).get(t) or N["types"][t]) not in fresh & stale)
    out = dict(old=O["record"], new=N["record"], accepted=N["accepted"], world=world, changed=changed, renamed={n: m for n, m in was.items() if n != m}, gone=gone, types=types, rows=N["rows"], lost=[])
    if not N["accepted"]: out["refused"] = N["refused"]; out["lost"] = untouched(O, N); return out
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
    # Where a function that puts something into a type is another one now, its parts may mean something else, also for a function that is the same.
    old_type = lambda t: t if t in O["types"] and O["types"][t] == N["types"][t] else next((x for x in O["types"] if O["types"][x] == N["types"][t]), None)
    def others(t):
        """The functions, new and old, that put something into t and have no counterpart in the other version."""
        o = old_type(t); a = collections.Counter(O["means"].get(o, {}).values()); b = collections.Counter(N["means"][t].values())
        return sorted({n for n, h in N["means"][t].items() if a[h] != b[h]} | {n + " (old)" for n, h in O["means"].get(o, {}).items() if a[h] != b[h] and n not in N["means"][t]})
    def root(names):
        """Of these the ones that changed themselves, if there are any. The rest only call them."""
        return [n for n in names if n.endswith(" (old)") or n in changed or O["promised"].get(was.get(n)) != N["promised"].get(n)] or names
    meant = {t: root(others(t)) for t in N["means"]}
    for r in N["rows"]:
        if r["guarantee"] == "answer" and r["after"] == "continues":
            r["meaning"] = sorted({n for t in r["looks_into"] for n in meant[t]})
            r["after"], r["because"] = ("unknown", [f"{', '.join(r['meaning'])}: not the same, and can have a part in what is put into a type that this looks into; whether its parts mean the same is not shown"]) if r["meaning"] else ("same behaviour", [])
    for r in N["rows"]: r["own"] = "same" if r["after"] in ("continues", "same behaviour") else "changed"     # what follows only waits for others
    # An assert that is evaluated holds wherever the program goes on. What a person answers for does not. Premises may wait for each other.
    moved = True
    while moved:
        moved = False
        for r in N["rows"]:
            bad = [p for p in r["relies"] if now[p]["ground"] in HUMAN and now[p]["after"] not in ("continues", "same behaviour")]; a = r["after"]
            if bad: r["waits_for"] = bad; r["after"] = a if a in ("unknown", "expired") else "unknown" if all(now[p]["after"] == "unknown" for p in bad) else "expired"; moved |= a != r["after"]
    kept = {(was.get(r["function"]), r["index"], r["guarantee"], r["ground"]) for r in N["rows"]}
    out["lost"] = [dict(r, after="expired", because=["it is not in the new version"]) for k, r in old.items() if k not in kept or was.get(k[0]) is None and k[0] not in was.values()]
    return out

def proofs(O, D, N, path):
    """A proof from elsewhere holds on only if it is the same proof, and every line that it names still is what it was made for."""
    now = {r["id"]: r for r in (N["rows"] if N["accepted"] else D["lost"])}; was = {r["pin"] for r in O["rows"]}; out = []
    for p in json.load(open(path)):
        on = lambda r, x: r["pin"] == x["pin"] and r["after"] in ("continues", "same behaviour") if not N["accepted"] else r["after"] in ("continues", "same behaviour") if x["pin"] in was and r["pin"] != x["pin"] else r["pin"] == x["pin"] and not r.get("waits_for")
        late = [x["id"] for x in p["of"] if x["id"] not in now or not on(now[x["id"]], x)]; lost = []
        for f in p.get("files", []):
            try: same = sha(open(os.path.join(os.path.dirname(os.path.abspath(path)), f["path"]), "rb").read()) == f["sha256"]
            except OSError: same = False
            if not same: lost.append(f["path"])
        out.append(dict(name=p["name"], after="expired" if late or lost or not p["of"] else "continues" if p.get("files") else "unknown", late=late, other_proof=lost, because=[] if p.get("files") else ["no file of the proof is pinned, so nobody can tell whether it is the same proof"]))
    return out

OWN, WAY, VALUE, ALL, REF, BELOW, MEANS = "自分の文が変わった", "ここへ来る道と引数が、この関数で決まる", "条件の値か、ここへ着くかが、この関数で決まる", "メモリを通して決まるので、一緒に動く関数は全部効く", "参照の先が生きているかは、一緒に動く関数の全部で決まる", "この関数を呼ぶので、答えと停止がこれに頼る", "動きは前と同じだが、読む欄に入る値をこの関数が決め得るので、欄の意味が前と同じかは分からない"
TYPE, WORLD, OTHER, NEW = "この型を使う", "どの根拠も、この上にある", "呼ぶ関数か、頼る約束が入れ替わった", "前の版には無かった"

def work(O, D, N):
    """What has to be looked at again, under what changed: [what, its name, where, [[row, why, what else changed for it], ...]]. A row that only waits is not work."""
    out = {("function", n): [] for n in D["changed"]} | {("type", t): [] for t in D["types"]} | {("world", w): [] for w in D["world"]}; F = N["functions"]
    for r in D["rows"]:
        if r["own"] == "same" or r["ground"] == "static": continue
        n = r["function"]; by = r.get("by"); f = r["depends"]["functions"]; why = []
        for c in D["changed"]:
            if c == n: why.insert(0, (("function", c), OWN))
            elif by: why += [(("function", c), WAY)] if c in by["above"] else [(("function", c), VALUE)] if c in f and any(c == b or c in below(F, b) for b in by["bodies"]) else []
            elif c in f: why.append((("function", c), ALL if r["operation"] == "assert" else REF if r["guarantee"] == "access" else BELOW))
        why += [(("type", t), TYPE) for t in D["types"] if t in r["depends"]["types"]]
        for w in D["world"]:
            if w != "what C promises" or not why and (r["depends"]["outside"] or r.get("outside")): why.append((("world", w), WORLD if w != "what C promises" else "Cがする約束に頼る"))
        for m in r.get("meaning", []):
            m = m.replace(" (old)", ""); why.append((("function", m) if m in D["changed"] else ("other", m + "（読む欄に入る値を決め得る関数。下で呼ぶ物か、約束が替わった、または無くなった）"), MEANS))
        if not why: why = [(("other", "ほか"), OTHER if n not in D["renamed"] and n in O["functions"] else NEW)]
        out.setdefault(why[0][0], []).append([r["id"], why[0][1], [x[1] for x, _ in why[1:]]])
    return [[k, n, F[n]["at"] if k == "function" else None, R] for (k, n), R in out.items()]

def below(F, n):
    seen, todo = set(), [n]
    while todo:
        for c in F[todo.pop()]["calls"]:
            if c not in seen: seen.add(c); todo.append(c)
    return seen

def show(D, N):
    P = print; rows = D["rows"]; now = {r["id"]: r for r in rows}
    if not D["accepted"]:
        P("新しい版は断られました。プログラム全体についての根拠は、まだありません。前の版の記録は、前の版には今も使えます。"); [P("  " + l) for l in D["refused"]]
        good = [r for r in D["lost"] if r["after"] != "unknown"]; F = list(dict.fromkeys(r["function"] for r in D["lost"])); whole = [n for n in F if all(r["after"] != "unknown" for r in D["lost"] if r["function"] == n)]
        P(f"前の版の {len(D['lost'])} 行のうち {len(good)} 行は、頼る文が1字も変わっていないので、直している間もそのまま残る。全部残る関数：{'、'.join(whole) or '無い'}。ほかの関数：{'、'.join(n for n in F if n not in whole) or '無い'}。"); return
    WHAT = {"function": "関数", "type": "型", "world": "土台", "other": "ほか"}; WORLDS = {"the compiler": "コンパイラ", "--contracts": "assert の扱い（--contracts）", "the C compiler": "Cコンパイラ", "what C promises": "Cとの約束の文"}
    SAY = {"boundary": "Cとの約束（どの1回の呼出しでも成り立つ事）", "access": "作者が引き受けた参照", "stop": "くり返しや再帰が終わる事", "answer": "答え"}; total = 0
    for what, name, at, R in D["work"]:
        P(f"{WHAT[what]} {WORLDS.get(name, name)}" + (f"（{at}）" if at else "") + (" が変わった。" if what != "other" else "：") + ("" if R else "人が確かめ直す物は無い。")); groups = {}; total += len(R)
        for i, why, more in R: groups.setdefault(("assert が偽にならない事" if now[i]["operation"] == "assert" else SAY[now[i]["guarantee"]], why, tuple(more)), []).append(now[i])
        for (say, why, more), rs in sorted(groups.items(), key=lambda g: (g[0][0] == "答え", g[0][1] != OWN)):
            P(f"  確かめ直す：{say}　" + "、".join(f"{r['function']} {r['at']}" + (f" {r['operation']}" if r["operation"] not in ("result", "assert") else "") for r in rs)); P(f"    なぜ：{why}。" + (f"ほかに {'、'.join(WORLDS.get(m, m) for m in more)} も変わった。" if more else ""))
    if D["gone"]: P("無くなった関数：" + "、".join(D["gone"]))
    wait = [r for r in rows if r["own"] == "same" and r["after"] not in ("continues", "same behaviour")]; say = lambda k: sum(r["after"] == k for r in rows)
    P(f"\n人が確かめ直す行 {total}。待つだけの行 {len(wait)}（自分の根拠は同じ。頼る約束を確かめ直せば、そのまま続く）。続く行 {say('continues')}。動きが前と同じ「答え」の行 {say('same behaviour')}（入力の意味が前と同じかは、見ていない。正しさの根拠には使えない）。機械が示し直した行 {sum(r['ground'] == 'static' and r['own'] != 'same' for r in rows)}。無くなった行 {len(D['lost'])}。")
    for p in D.get("proofs", []): P(f"証明 {p['name']}：{p['after']}" + "".join(f"（{t}：{', '.join(x)}）" for t, x in (("行が変わった", p["late"]), ("証明の中身が変わった", p["other_proof"]), ("理由", p["because"])) if x))
    if N["outside"]: P("Cとの約束の文：どの1回の呼出しでも成り立つ事として読んだ。「最初の呼出しでは」「1度しか呼ばない」は、この道具では言えない。")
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
    if D["accepted"]: D["work"] = work(O, D, N)
    if g.proofs: D["proofs"] = proofs(O, D, N, g.proofs)
    print(json.dumps(D, indent=1, ensure_ascii=False)) if g.json else show(D, N)
if __name__ == "__main__": main()
