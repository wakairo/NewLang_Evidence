"""Recheck threshold or classification flags against identical public input."""
import argparse
from pathlib import Path
import json
from statistics import median
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "tdata"))
from measure import execute, EXPORT, EXTERN

parser = argparse.ArgumentParser()
parser.add_argument("comparison", type=Path)
parser.add_argument("out", type=Path)
params = parser.parse_args()
rows = json.loads(params.comparison.read_text())["t"]["all"]
params.out.mkdir(exist_ok=False)
results = {}

def source_for(group, name):
    kind, sub = group.split("/", 1)
    if kind == "fixed":
        return root / "tdata/public-corpus" / sub / (name + ".nl")
    return root / "tdata/public-sets" / kind / sub / (name + ".nl")

for mode, summary in rows.items():
    flags = {}
    for group_name in (*summary["outcome_changes"], *summary["first_diagnostics"],
                       *summary["first_errors"], *summary["exit_changes"],
                       *summary["c_presence_changes"]):
        flags[tuple(group_name)] = "status-or-diagnostic"
    for group_name, _, _ in (*summary["timing_flags"], *summary["memory_flags"]):
        flags.setdefault(tuple(group_name), "resources")
    for group_name, _, _ in (*summary["near_timing_flags"], *summary["near_memory_flags"]):
        flags.setdefault(tuple(group_name), "near-resource-threshold")
    for i, ((group, case), reason) in enumerate(flags.items()):
        source = source_for(group, case)
        label = f"{mode}-{i:03}"
        result = {"mode": mode, "group": group, "case": case, "reason": reason, "samples": []}
        (params.out / f"{label}.nl").write_bytes(source.read_bytes())
        data = source.read_bytes()
        for n in range(3):
            order = ("base", "candidate") if n % 2 == 0 else ("candidate", "base")
            sample = {}
            for branch in order:
                with TemporaryDirectory(dir=root / "tmp") as t:
                    work = Path(t)
                    args = ["--check"] if mode == "check" else ["--emit-c17-to", "out.c"]
                    if mode != "check" and (EXPORT.search(data) or EXTERN.search(data)):
                        args = ["--emit-c-library", "lib"]
                        if EXTERN.search(data):
                            (work / "e.h").touch()
                            args.extend(["--c-header", "e.h"])
                    binary = root / f"build-{branch}/newlangc"
                    sample[branch], output = execute([binary, *args, source], work)
                    (params.out / f"{label}-{n}-{branch}.txt").write_text(output)
            result["samples"].append(sample)
        result["median"] = {
            branch: {key: median(x[branch][key] for x in result["samples"])
                     for key in ("cpu_s", "wall_s", "peak_rss_kib")}
            for branch in ("base", "candidate")
        }
        results[label] = result
        print(group, case, mode, result["median"], flush=True)
        (params.out / "results.json").write_text(json.dumps(results,indent=2)+"\n")
if not results:
    (params.out / "results.json").write_text("{}\n")
