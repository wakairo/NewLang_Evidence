"""判定の表。python3 -I verdict.py RECHECK V_FUNCTIONS V_VULNS  （規則は RULES.md）"""
import collections, itertools, pathlib, re, sys

R = pathlib.Path(sys.argv[1])
tsv = lambda p: [l.split("\t") for l in pathlib.Path(p).read_text().splitlines()[1:]]
rows = {i: m.split(",") for i, m in tsv(sys.argv[2])}
cause = {i: c for i, c, _ in tsv(sys.argv[3])} | {"CVE-2023-38039": "量"}
need = {r[0]: (r[1], set(filter(None, r[2].split(",")))) for r in tsv(R / "needs.tsv")}
assert len(need) == 40
print("== 頻度：原形のまま書けた数")
for k in "BNAOLKCTX":
    ids = [i for i in need if k in rows[i]]
    print(k, f"{sum(need[i][0] == '書ける' for i in ids)}/{len(ids)}", sep="\t")
print("計", f"{sum(v[0] == '書ける' for v in need.values())}/40", sep="\t")
no = {i: s for i, (r, s) in need.items() if r == "書けない"}
print("== 足りない機能（関数の数、それだけで止まる数）")
for f, n in collections.Counter(x for s in no.values() for x in s).most_common():
    print(f, n, sum(s == {f} for s in no.values()), sep="\t")
feats = sorted({x for s in no.values() for x in s})
for size in (1, 2, 3):
    best = max(itertools.combinations(feats, size), key=lambda c: sum(s <= set(c) for s in no.values()))
    print(f"{size}つ足すなら", "＋".join(best), f"+{sum(s <= set(best) for s in no.values())}", sep="\t")
core = collections.defaultdict(dict)
for r in tsv(R / "cores.tsv"):
    core[r[0]][r[1]] = r[2:]
split = {(r[0], r[1]): r[3:] for r in tsv(R / "split_c.tsv")}
speed = collections.defaultdict(list)
for r in tsv(R / "speed.tsv"):
    speed[r[0]].append((r[1], float(r[2])))
print("== 被害の核\n不具合\t行\t普通のCに対して\t解析を足したCに対して\t（追加）別の翻訳単位の普通のC／解析\t悪い点")
tot = collections.defaultdict(collections.Counter)
NOISE = {"unused-but-set-variable", "-"}  # 誤りそのものの警告ではない
for cve in sorted(core):
    c = core[cve]
    native = lambda k: c[k][4].startswith("native")
    assert c["ok"][4] == "native" and c["ok"][0] == "-"
    stop = not native("bad")
    hit = lambda cells: bool(set(",".join(cells).split(",")) - NOISE)
    plain, more = hit(c["bad"][:1]), hit(c["bad"][:3])
    sp = split[cve, "bad"]
    cond2, other = [], []
    ratio = int(c["ok"][6]) / int(c["ok"][5])
    if ratio > 1.5: cond2.append(f"行数{ratio:.2f}倍")
    slow = [f"{o}で{x:.2f}倍" for o, x in speed[cve] if x > 1.2]
    if slow: cond2.append("遅い(" + "、".join(slow) + ")")
    if not native("alt"): other.append("正しい別の書き方を断る")
    out = []
    for caught in (plain, more, hit(sp[:1]), hit(sp)):
        good, bad = stop and not caught, bool(cond2 or other) or (caught and not stop)
        out.append("得失あり" if good and bad else "改善" if good else "悪化" if bad else "同程度")
    if not stop and more: other.append("Cが警告する誤りを通す")
    for j, v in enumerate(out): tot[cause[cve]][j, v] += 1
    if cve not in speed: other.append("速さ未測定")
    print(cve, cause[cve], out[0], out[1], f"{out[2]}／{out[3]}", "、".join(other + [x + "【条件2】" for x in cond2]) or "-", sep="\t")
print("== 行ごとの分布（核）\n行\t普通のC\t解析を足したC\t別の翻訳単位の普通のC\t別の翻訳単位で解析")
for k in ("B", "N", "L", "A", "量"):
    print(k, *["、".join(f"{v}{tot[k][j, v]}" for v in ("改善", "得失あり", "同程度", "悪化") if tot[k][j, v]) for j in range(4)], sep="\t")
