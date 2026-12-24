"""python3 -I tally.py V_FUNC V_VULN F_FUNC F_VULN VULN_JSON : 集計と一致率を出す。"""
import collections, json, sys

ROWS = "BNAOLKCTX"


def tsv(path):
    rows = [l.split("\t") for l in open(path, encoding="utf-8").read().splitlines() if l.strip()]
    return {r[0]: r[1:] for r in rows if r[0] != "id"}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, None if pe == 1 else (po - pe) / (1 - pe)


def show(p):
    return f"{p[0]:.0%}\t" + ("-" if p[1] is None else f"{p[1]:.2f}")


vf, vv, ff, fv = map(tsv, sys.argv[1:5])
sev = {x["aliases"][0]: x["database_specific"].get("severity") for x in json.load(open(sys.argv[5])) if x.get("aliases")}
split = lambda s: {x.strip() for x in s.split(",")}
print("== 頻度（V、関数200）\n行\t計\tcurl\tsqlite\tmusl\tzlib")
for r in ROWS:
    hit = [i for i in vf if r in split(vf[i][0])]
    print(r, len(hit), *[sum(i[0] == c for i in hit) for c in "csmz"], sep="\t")
print("== 被害（V、87）\n行\t計\tHigh以上\t結果")
for r in list(ROWS[:-1]) + ["不明"]:
    hit = [i for i in vv if vv[i][0] == r]
    res = collections.Counter(vv[i][1] for i in hit).most_common()
    print(r, len(hit), sum(sev[i] in ("High", "Critical") for i in hit), " ".join(f"{k}{n}" for k, n in res), sep="\t")
print("== 一致（関数）\n行\tV\tF\t一致\tκ")
ids = sorted(ff)
for r in ROWS:
    a, b = [r in split(vf[i][0]) for i in ids], [r in split(ff[i][0]) for i in ids]
    print(r, sum(a), sum(b), show(kappa(a, b)), sep="\t")
print("全部の印が同じ", sum(split(vf[i][0]) == split(ff[i][0]) for i in ids), len(ids))
ids = sorted(fv)
for c, name in ((0, "原因"), (1, "結果")):
    print(f"== 一致（不具合の{name}）", show(kappa([vv[i][c] for i in ids], [fv[i][c] for i in ids])))
print("== 食い違い")
for i in sorted(ff):
    if split(vf[i][0]) != split(ff[i][0]):
        print(i, "V", vf[i][0], "F", ff[i][0], sep="\t")
for i in ids:
    if vv[i][:2] != fv[i][:2]:
        print(i, "V", *vv[i], "F", *fv[i][:2], sep="\t")
print("== 時期別（V、CVEの年）\n行\t〜2015\t2016-19\t2020-25\t2026\t2026のHigh以上")
yr = lambda i: int(i.split("-")[1])
for r in list(ROWS[:-1]) + ["不明"]:
    hit = [i for i in vv if vv[i][0] == r]
    n = [sum(a <= yr(i) <= b for i in hit) for a, b in ((0, 2015), (2016, 2019), (2020, 2025), (2026, 9999))]
    print(r, *n, sum(yr(i) == 2026 and sev[i] in ("High", "Critical") for i in hit), sep="\t")
u = [i for i in vf if split(vf[i][0]) & {"B", "N"}]
print("BかNの関数", len(u), " BかNの不具合", sum(vv[i][0] in "BN" for i in vv), " High以上の計", sum(sev[i] in ("High", "Critical") for i in vv))
