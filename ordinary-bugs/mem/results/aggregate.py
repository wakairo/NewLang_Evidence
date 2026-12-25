"""当たり（hits.txt）を実行の組に戻して数える。
使い方: python3 -I aggregate.py <展開した runs のフォルダ> <hits.txt>"""
import collections, glob, hashlib, json, os, sys

runs_dir, hits_path = sys.argv[1:3]
hits, unsure = {}, set()
for line in open(hits_path, encoding="utf-8"):
    if line.startswith("#"):
        continue
    item, ids = line.split(":")
    for h in ids.split():
        hits[h.rstrip("?")] = int(item)
        if h.endswith("?"):
            unsure.add(h.rstrip("?"))

table = collections.defaultdict(list)   # (題材, 組) -> [見つけたか]
used = set()
for path in sorted(glob.glob(os.path.join(runs_dir, "*.json"))):
    name = os.path.basename(path)[:-5]
    model, scope, effort, rest = name.split(".", 3)
    item, version = rest.split(".")[0].split("-")
    ids = {hashlib.sha256(f"{name}|{k}|mem".encode()).hexdigest()[:8] for k in range(200)}
    found = {h for h in ids if hits.get(h) == int(item)}
    used |= found
    table[int(item), f"{model}.{scope}.{version}"].append(
        "?" if found and found <= unsure else "o" if found else "-")
assert used == set(hits), set(hits) - used

groups = sorted({g for _, g in table})
print("題材", *groups, sep="\t")
for item in sorted({i for i, _ in table}):
    print(item, *("".join(table.get((item, g), [])) or "." for g in groups), sep="\t")
print()
for g in groups:
    cells = {i: v for (i, gg), v in table.items() if gg == g}
    runs = [x for v in cells.values() for x in v]
    print(g, f"実行 {len(runs)}、見つけない {runs.count('-')}、迷い {runs.count('?')}",
          "全回見逃した題材", [i for i in sorted(cells) if set(cells[i]) == {"-"}])
