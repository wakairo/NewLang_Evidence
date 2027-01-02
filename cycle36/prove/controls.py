"""controls.py NEWLANGC DIR COUNT: answers that are lost, old, for something else or go round in a circle. None of them may count as shown.
DIR is that of numbers.py --out, whose truth comes from every input."""
import collections, copy, glob, json, random, sys
from concurrent.futures import ProcessPoolExecutor
import duties, ir, prove
GOOD = ("confirmed", "assumed", "conditional")
def one(job):
    a, b = go(job, None); c, d = go(job, "go"); return a + collections.Counter({"from go: " + k: v for k, v in c.items()}), b + d
def go(job, start):
    cc, f = job; n = collections.Counter(); bad = []; r = random.Random(f); src = f[:-4] + "nl"; unit = ir.Unit(cc, src)
    if not unit.readable: return n, bad
    D, gaps = duties.listed(unit, {}, start); whole = prove.Whole_unit(unit, {}, 3000); A = []
    for x in unit.functions: A += whole.decided(x)
    want = {"source": prove.sha(src), "compiler": "c", "rules": None, "usize": 64}; rec = {**want, "answers": A}
    look = lambda record, w=want, d=D: duties.audit(unit, {}, d, gaps, json.loads(json.dumps(record)), w, start)
    name = lambda d: (d["function"], d["kind"], tuple(d["byte"]), d["needs"], tuple(d.get("through", []))); base = {name(d): d["state"] for d in look(rec)}; n["programs"] += 1
    for s in base.values(): n["duty " + s] += 1
    truth = {"%d:%d" % (s["line"], s["column"]): s["breaks"] or s["stops"] for s in json.load(open(f))["sites"]}
    at = collections.defaultdict(list)
    for d in look(rec): at[d["at"]].append(d)
    for p, ds in at.items():            # a place can have two duties, and the truth is of the place
        if truth.get(p) and all(d["state"] in GOOD for d in ds): bad.append((src, "shown, and an input breaks it", ds))
        for d in ds:
            if d["state"] == "rejected": bad.append((src, "rejected", d))
    def must(what, states, test):
        n[what] += 1
        if not test(states): bad.append((src, what))
    listed = {name(d) for d in D}
    own = [i for i, a in enumerate(A) if name(a) in listed and a["kind"] in ("operation", "assert")]
    if not own: return n, bad
    i = r.choice(own); a = A[i]; k = name(a)
    lost = dict(rec, answers=A[:i] + A[i + 1:]); S = {name(d): d["state"] for d in look(lost)}
    # Of a call that is opened, the proof for every call of the callee can stand in.
    n["of these, the callee's own proof stands in"] += S[k] in GOOD
    must("one answer lost", S, lambda S: (S[k] not in GOOD or start and k[4] and S[k] == "confirmed" and base[k] in GOOD) and len(S) == len(base) and not any(S[x] in GOOD and base[x] not in GOOD for x in S))
    for field, v in (("source", "0" * 64), ("compiler", "d"), ("usize", 32), ("rules", "x")): must("answers for another " + field, look(dict(rec, **{field: v})), lambda S: all(d["state"] == "rejected" for d in S))
    for i in own:
        a = A[i]
        if a["answer"] != "refuted": continue
        for what, premises in (("the condition itself as its premise", [prove.key(a)]), ("a requires that nobody gave", ["requires `%s`" % a["needs"]]), ("no word of its premises", None), ("the compiler's word for an assert", "by-check")):
            if premises == "by-check" and a["kind"] != "assert": continue
            b = copy.deepcopy(A); b[i] = {**{x: a[x] for x in ("function", "kind", "at", "byte", "needs", "through") if x in a}, "answer": premises if premises == "by-check" else "proved", "basis": {"solver": "z3", **({} if premises is None else {"premises": premises})}}
            must(what, {name(d): d["state"] for d in look(dict(rec, answers=b))}, lambda S: S[name(a)] not in GOOD)
        later = [x for x in D if x["function"] == a["function"] and x["byte"][0] > a["byte"][1] and x["kind"] == "assert" and "through" not in x and "through" not in a]
        # An argument stands before its operation in the run, so take what does not have the later one as its premise.
        later = [x for x in later if prove.key(x) not in next(d for d in D if name(d) == name(a))["premises"]]
        if later:
            b[i]["basis"]["premises"] = [prove.key(later[0])]; must("a later assert as the premise", {name(d): d["state"] for d in look(dict(rec, answers=b))}, lambda S: S[name(a)] not in GOOD)
    return n, bad
if __name__ == "__main__":
    F = sorted(glob.glob(sys.argv[2] + "/*.json"))[:int(sys.argv[3])]; N = collections.Counter(); bad = []
    with ProcessPoolExecutor(4) as e:
        for n, b in e.map(one, [(sys.argv[1], f) for f in F], chunksize=4): N += n; bad += b
    for k, v in sorted(N.items()): print("%7d %s" % (v, k))
    print("%7d wrong" % len(bad)); [print("  ", str(x)[:500]) for x in bad[:5]]
