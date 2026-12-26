"""How many cases reach Pank, for every order of adding features (Compiler #2526, part 2).

Input TSV: id <TAB> needs. `needs` is a comma list of feature codes; alternatives that
each suffice are separated by `|` (e.g. `C1,S1|C1,O1`). `-` = reachable today,
`X` in a list = something outside the table is needed, so it never counts.
    python3 -I reach.py cases.tsv
"""
import itertools, sys
def load(p):
    r = {}
    for l in open(p, encoding="utf-8"):
        l = l.rstrip("\n")
        if not l or l.startswith("#"): continue
        i, n = l.split("\t")[:2]
        r[i] = [frozenset(x.strip() for x in a.split(",") if x.strip() not in ("", "-")) for a in n.split("|")]
    return r
def hit(r, have): return sorted(i for i, alts in r.items() if any(a <= have for a in alts))
def main(p):
    r = load(p); f = sorted({c for alts in r.values() for a in alts for c in a} - {"X"})
    if len(f) > 9: sys.exit("more than 9 features: group them first")
    print("cases", len(r), "| today", len(hit(r, frozenset())), "| with everything", len(hit(r, frozenset(f))))
    print("\nsmallest sets for each count")
    best = {}
    for k in range(len(f) + 1):
        for c in itertools.combinations(f, k):
            n = len(hit(r, frozenset(c)))
            if n > max(best, default=-1): best[n] = []; size = k
            if n in best and (not best[n] or len(best[n][0]) == k): best[n].append(c)
    for n in sorted(best): print(n, " or ".join("+".join(c) or "(nothing)" for c in best[n]))
    print("\norders, best first (count after each step)")
    rows = []
    for o in itertools.permutations(f):
        s = [len(hit(r, frozenset(o[:k + 1]))) for k in range(len(o))]
        rows.append((s, o))
    rows.sort(key=lambda x: (-sum(x[0]), x[1]))
    for s, o in rows[:12]: print(" -> ".join(f"{c}:{n}" for c, n in zip(o, s)))
if __name__ == "__main__": main(sys.argv[1])
