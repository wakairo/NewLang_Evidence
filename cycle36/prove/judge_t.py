"""judge_t.py NEWLANGC DIR: this tool against the fixed set of Track T (numbers.py --out DIR), whose truth comes from all 131,072 inputs."""
import collections, glob, json, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import duties, ir, prove, rules as contracts
def one(job):
    cc, f = job; n = collections.Counter(); bad = []; t = json.load(open(f)); src = f[:-4] + "nl"
    try: unit = ir.Unit(cc, src)
    except SystemExit: n["programs with no IR"] += 1; return n, bad
    kind = "accepted" if unit.accepted else "refused"; n["programs " + kind] += 1
    if not unit.readable: n["programs unsupported (refused for more than a number)"] += 1; n["sites unsupported"] += len(t["sites"]); n["claims unsupported"] += len(t["claims"]); return n, bad
    with tempfile.NamedTemporaryFile("w", suffix=".rules") as r:
        r.write("fn go\n" + "".join("    ensures %s\n" % c["claim"] for c in t["claims"])); r.flush(); R = contracts.read(r.name, unit) if t["claims"] else {}
    D, gaps = duties.listed(unit, R); at = collections.defaultdict(list)
    for d in D:
        if d["kind"] in ("operation", "assert"): at[d["at"]].append(d)
    want = {"%d:%d" % (s["line"], s["column"]): s for s in t["sites"]}
    zero = {k for k in want if want[k]["kind"] != "conversion"}
    extra = {p for p in set(at) - set(want) if all(d["needs"].endswith(" fits " + d["needs"].split()[-1]) and "(" in d["needs"] for d in at[p])}
    n["conversions that only this tool lists"] += len(extra)
    if set(at) - extra != set(want): 
        n["programs whose list differs"] += 1; bad.append((f, "list", sorted(set(at) ^ set(want)), [g["why"] for g in gaps]))
    whole = prove.Whole_unit(unit, R, 3000)
    try: top = whole.decided("go")
    except SystemExit as e: return n, bad + [(f, "stopped", str(e))]
    n["unsupported places"] += sum(a["kind"] == "unsupported" for k in whole.done.values() for a in k)
    HOLDS = ("proved", "by-check", "conditional")
    for p, s in want.items():
        s["breaks"] |= s["stops"]
        own = [a for d in at.get(p, []) for a in whole.done.get(d["function"], []) if a["at"] == p and a["kind"] in ("operation", "assert") and "through" not in a]
        deep = [a for a in top if a["at"] == p and a["kind"] in ("operation", "assert")]; say = [a["answer"] for a in deep]
        v = "breaks" if "refuted" in say else "holds" if own and all(a["answer"] in HOLDS for a in own) or say and all(x in HOLDS for x in say) else "open" if say or not own and p not in at else "not reached"
        if p not in at: v = "not listed"
        n["sites %s, truth %s" % (v, "breaks" if s["breaks"] else "holds")] += 1
        if v in ("holds", "not reached") and s["breaks"] or v == "breaks" and not s["breaks"]: bad.append((f, p, v, s, say))
    for c in t["claims"]:
        say = [a["answer"] for a in top if a["kind"] == "ensures" and a["needs"] == c["claim"]]
        v = "false" if "refuted" in say else "true" if all(x in HOLDS for x in say) else "open"
        n["claims %s, truth %s" % (v, str(c["true"]).lower())] += 1
        if v != "open" and v != str(c["true"]).lower(): bad.append((f, c, v, say))
    return n, bad
if __name__ == "__main__":
    F = sorted(glob.glob(sys.argv[2] + "/*.json")); N = collections.Counter(); bad = []
    with ProcessPoolExecutor(4) as e:
        for n, b in e.map(one, [(sys.argv[1], f) for f in F], chunksize=4): N += n; bad += b
    for k, v in sorted(N.items()): print("%7d %s" % (v, k))
    print("%7d wrong" % len(bad)); [print("  ", str(x)[:400]) for x in bad[:int(os.environ.get("SHOW", 8))]]
