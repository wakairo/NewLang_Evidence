from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent

def rows(file):
    return list(map(json.loads, (root/file).read_text().splitlines()))

paired = rows("paired-public-f.jsonl")
assert len(paired) == 20389
focus = defaultdict(list)
for row in rows("focus-paired.jsonl"):
    focus[Path(row["name"]).stem].append(row)
assert set(focus) == {"G07","V07","B19","S30"} and all(len(v)==3 for v in focus.values())

def stats(items, side, mode, use_sum):
    entries = [row[f"{side}_{mode}"] for row in items]
    reduce_time = sum if use_sum else median
    return {
        "outcomes": Counter(v["outcome"] for v in entries),
        "cpu_seconds": round(reduce_time(v["cpu_s"] for v in entries), 3),
        "wall_seconds": round(reduce_time(v["wall_s"] for v in entries), 3),
        "max_rss_kib": max(v["peak_rss_kib"] for v in entries),
    }

summary = {"public_f_paired":{}, "focus_paired":{}}
for mode in ("check","emit"):
    left, right = ("base_"+mode,"candidate_"+mode)
    summary["public_f_paired"][mode] = {
        "cases": len(paired),
        "base": stats(paired,"base",mode,True),
        "candidate": stats(paired,"candidate",mode,True),
        **{key+"_differences": sum(x[left][key]!=x[right][key] for x in paired)
            for key in ("outcome","rc","first_diagnostic","first_error")},
    }
for case, entries in focus.items():
    summary["focus_paired"][case] = {}
    for mode in ("check","emit"):
        summary["focus_paired"][case][mode] = {
            "base": stats(entries,"base",mode,False),
            "candidate": stats(entries,"candidate",mode,False),
            "first_error": [e["candidate_"+mode]["first_error"] for e in entries],
        }
(root/"timing-summary.json").write_text(json.dumps(summary,indent=2)+"\n")
for m, row in summary["public_f_paired"].items():
    print("F paired",m,row)
for case, rows in summary["focus_paired"].items():
    print(case, [(m, a["base"]["cpu_seconds"], a["candidate"]["cpu_seconds"],
                 a["base"]["max_rss_kib"], a["candidate"]["max_rss_kib"])
                for m,a in rows.items()])
