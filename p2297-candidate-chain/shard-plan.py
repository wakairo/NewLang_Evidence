import json
from pathlib import Path
import runpy
import sys

inventory = json.loads(Path(sys.argv[1]).read_text())
items = {
    row["name"]: (row["command"], {p["name"]: p["value"] for p in row["properties"]})
    for row in inventory["tests"]
}
tools = runpy.run_path(".github/asan-shards/run.py")
plan = tools["plan"](items, tools["measured_hints"](Path(".github/asan-shards/light-hints.tsv")))
for shard, names in plan.items():
    print(shard, len(names), tools["fingerprint"](names))
    for test in sorted(n for n in names if n.startswith("p2297_")):
        print(" ", test, "TIMEOUT", items[test][1].get("TIMEOUT"))
