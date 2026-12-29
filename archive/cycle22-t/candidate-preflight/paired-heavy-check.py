"""Compare three fixed binaries on a public editing-suite CHECK case."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib import import_module
import json
import os
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory


measure = import_module("measure-public")
ROOT = measure.ROOT
CGROUP = Path("/sys/fs/cgroup")
SOURCE = ROOT / "public-sets/editing/oneside/r20-L1-403-12.nl"
SOURCE_SHA = "fab67ae7f6bccca274610fcb9cd47c6280c2a617feee464d34d26659ffb3d774"
ORDER = (("baseline", "c222", "trial"), ("trial", "c222", "baseline"))
BASE_SHA = "f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9"
C222_SHA = "6f5377533c2206d72e7d6066a5b0538637e5ee069c6e43aadeaf1ffab15442b0"


def snapshot():
    counters = (CGROUP / "cpu.stat").read_text().splitlines()
    return {"time_utc": datetime.now(timezone.utc).isoformat(), "loadavg": os.getloadavg(),
            "cpu_stat": {key: int(value) for key, value in (line.split() for line in counters)}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("trial", type=Path)
    parser.add_argument("trial_sha256")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compilers = {"baseline": ROOT / "build-fb131b48/newlangc",
                 "c222": ROOT / "private-c222b1a9/newlangc", "trial": args.trial.resolve(strict=True)}
    digests = {"baseline": BASE_SHA, "c222": C222_SHA, "trial": args.trial_sha256}
    for version, filename in compilers.items():
        if sha256(filename.read_bytes()).hexdigest() != digests[version]:
            raise ValueError(f"Compiler bytes differ for {version}")
    if sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Input bytes differ from the public ledger")

    args.output.mkdir(exist_ok=True)
    plan = {"input": str(SOURCE), "input_sha256": SOURCE_SHA, "binary_sha256": digests,
            "binary_locations": {version: str(path) for version, path in compilers.items()},
            "order": ORDER, "args": ["--check"], "wall_limit_s": 180,
            "address_space_limit_bytes": 4294967296, "cpu_limit_s": 150,
            "available_cpu_ids": sorted(os.sched_getaffinity(0)),
            "cpu_quota": (CGROUP / "cpu.max").read_text().strip()}
    with (args.output / "plan.json").open("x") as stream:
        json.dump(plan, stream, indent=2)
        stream.write("\n")

    samples = []
    with (args.output / "runs.jsonl").open("x") as stream:
        for sequence, versions in enumerate(ORDER, start=1):
            for version in versions:
                before = snapshot()
                with TemporaryDirectory(dir=args.output) as folder:
                    result, _ = measure.execute([compilers[version], "--check", SOURCE], folder,
                                                record_rusage=True)
                after = snapshot()
                deltas = {key: value - before["cpu_stat"][key]
                          for key, value in after["cpu_stat"].items()}
                sample = {"sequence": sequence, "version": version, "before": before, "after": after,
                          "cgroup_cpu_delta": deltas, **result}
                samples.append(sample)
                stream.write(json.dumps(sample) + "\n")
                stream.flush()
                print(sequence, version, result["outcome"], result["cpu_s"],
                      result["rusage"]["major_faults"], flush=True)

    summary = {}
    for version in compilers:
        rows = [sample for sample in samples if sample["version"] == version]
        summary[version] = {field: median(row[field] for row in rows)
                            for field in ("wall_s", "cpu_s", "peak_rss_kib")}
        summary[version].update({field: median(row["rusage"][field] for row in rows)
                                 for field in rows[0]["rusage"]})
        summary[version]["statuses"] = [{field: row[field] for field in ("rc", "outcome", "first_error")}
                                        for row in rows]
    with (args.output / "summary.json").open("x") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
