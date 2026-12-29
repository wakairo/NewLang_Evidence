"""Compare three fixed compiler builds using the public Track T measurement."""
import importlib
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

t_root, base, fixed, trial = [Path(arg).resolve() for arg in sys.argv[1:5]]
sys.path.insert(0, str(t_root))
measure = importlib.import_module("measure-public")
root = Path(__file__).resolve().parent
compilers = {"baseline": base, "fixed": fixed, "trial": trial}
cases = (
    ("oneside/r20-L1-403-12.nl", ["--check"],
     "fab67ae7f6bccca274610fcb9cd47c6280c2a617feee464d34d26659ffb3d774"),
    ("onecheck/r18-L06-68.nl", ["--check"],
     "621f52aeb48fc77b9dbc767c4bcff51ac5a2ed75483d5530c0d0feb352485434"),
    ("oneside/r19-L01-298-9.nl", ["--emit-c-library", "lib"],
     "198eec0b6d678594e70a23362f9382321243e421caa0b8d47cbd9da2e405a1c2"),
)
order = (("baseline", "fixed", "trial"), ("trial", "fixed", "baseline"))
fingerprints = {label: sha256(path.read_bytes()).hexdigest() for label, path in compilers.items()}
assert fingerprints["baseline"] == "f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9"
assert fingerprints["fixed"] == "6f5377533c2206d72e7d6066a5b0538637e5ee069c6e43aadeaf1ffab15442b0"
plan = {"compilers": fingerprints, "sources": cases, "order": order,
        "limits": {"as_bytes": 4294967296, "cpu_s": 150, "wall_s": 180}}
(root / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
raw = root / "runs.jsonl"
summaries = {}
with raw.open("x") as log:
    for relative, entries, digest in cases:
        source = t_root / "public-sets" / "editing" / relative
        assert sha256(source.read_bytes()).hexdigest() == digest
        rows = []
        for repeat, versions in enumerate(order, start=1):
            for version in versions:
                with TemporaryDirectory(dir=root) as directory:
                    scratch = Path(directory)
                    results, output = measure.execute([compilers[version], *entries, source], scratch)
                    generated = {
                        item.name: sha256(item.read_bytes()).hexdigest()
                        for item in sorted(scratch.glob("lib.*"))
                    }
                row = {"case": relative, "entries": entries, "repeat": repeat, "version": version,
                       **results, "generated_sha256": generated}
                rows.append(row)
                log.write(json.dumps(row) + "\n")
                log.flush()
                (root / f"{source.stem}.{repeat}.{version}.out").write_text(output)
                print(relative, repeat, version, row["outcome"], row["cpu_s"],
                      row["wall_s"], row["peak_rss_kib"], flush=True)
        metrics = {
            metric: {version: median(row[metric] for row in rows if row["version"] == version)
                     for version in compilers}
            for metric in ("cpu_s", "wall_s", "peak_rss_kib")
        }
        equal = all(
            row[field] == rows[0][field]
            for row in rows
            for field in ("outcome", "rc", "first_diagnostic", "first_error", "generated_sha256")
        )
        summaries[relative] = {"medians": metrics, "equal_outcomes_and_outputs": equal}
        (root / "summary.json").write_text(json.dumps(summaries, indent=2) + "\n")
