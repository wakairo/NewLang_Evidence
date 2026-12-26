"""python3 -I reach.py : needs.tsv から、足す組ごとに新しく届く関数を出す"""
import itertools, pathlib
R = [l.split("\t") for l in (pathlib.Path(__file__).parent / "needs.tsv").read_text().splitlines()[1:]]
assert len(R) == 40
now = [r[0] for r in R if r[1]]
need = {r[0]: set(r[2].split(",")) for r in R if not r[1]}
F = sorted({f for s in need.values() for f in s})
hit = lambda c: [i for i, s in need.items() if s <= set(c)]
print("今", len(now), *now)
for f in F: print(f"{f}\t関わる {sum(f in s for s in need.values())}\t単独 +{len(hit([f]))}\t{' '.join(hit([f]))}")
for k in (2, 3, 4):
    c = [(len(hit(x)), x) for x in itertools.combinations(F, k)]; m = max(c)[0]
    print(f"{k}つ: 最大 +{m}", *("＋".join(x) + f"（{' '.join(hit(x))}）" for n, x in c if n == m), sep="\n  ")
