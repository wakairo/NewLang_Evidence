"""Repeat fixed editing cases serially, alternating baseline and candidate."""

import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory


measure = import_module("measure-public")
ROOT = measure.ROOT
BASE = ROOT / "measurements/fb131b48"
PRIVATE = ROOT / "private-c222b1a9"
EXPECTED_BINARY_DIGEST = {
    "baseline": "f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9",
    "candidate": "6f5377533c2206d72e7d6066a5b0538637e5ee069c6e43aadeaf1ffab15442b0",
}
COMPILERS = {"baseline": ROOT / "build-fb131b48/newlangc", "candidate": PRIVATE / "newlangc"}
SELECTIONS = (
    ("heaviest accepted C generation", "emit", "editing/oneside", "r19-L01-298-9"),
    ("heaviest rejected CHECK", "check", "editing/oneside", "r20-L1-403-12"),
    ("highest CPU ratio for CHECK", "check", "editing/onecheck", "r18-L06-68"),
    ("highest CPU ratio for C generation", "emit", "editing/onecheck", "r19-L06-235"),
)
ORDER = (("baseline", "candidate"), ("candidate", "baseline"))
METRICS = ("wall_s", "cpu_s", "peak_rss_kib")


def read_cases(path, keys):
    values = {}
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            key = row["group"], row["name"]
            if key in keys:
                values[key] = row
    return values


def freeze():
    keys = {(group, name) for _, _, group, name in SELECTIONS}
    inputs = {(row[0], row[1]): row for row in measure.public_rows(only_editing=True)}
    baseline = read_cases(BASE / "public.jsonl", keys)
    candidate = read_cases(PRIVATE / "editing.jsonl", keys)
    for version, binary in COMPILERS.items():
        if sha256(binary.read_bytes()).hexdigest() != EXPECTED_BINARY_DIGEST[version]:
            raise ValueError(f"Compiler digest differs for {version}")

    cases = []
    for criterion, mode, group, name in SELECTIONS:
        key = group, name
        _, _, source, oracle = inputs[key]
        digest = sha256(source.read_bytes()).hexdigest()
        if digest != oracle["sha256"] or any(digest != rows[key]["sha256"] for rows in (baseline, candidate)):
            raise ValueError(f"Input digest differs for {group}/{name}")
        cases.append({"criterion": criterion, "group": group, "name": name, "mode": mode,
                      "source": str(source), "sha256": digest, "previous_baseline": baseline[key][mode],
                      "previous_candidate": candidate[key][mode]})
    plan = {"case_selection": "Highest baseline CPU among the specified successful or rejected cases; highest candidate/baseline CPU ratios with baseline at least 0.5 seconds.",
            "binary_sha256": EXPECTED_BINARY_DIGEST, "serial_order": ORDER,
            "limits": {"as_bytes": 4294967296, "cpu_s": 150, "wall_s": 180}, "cases": cases}
    with (PRIVATE / "paired-editing-plan.json").open("x") as stream:
        json.dump(plan, stream, indent=2)
        stream.write("\n")
    return cases


def record(cases):
    with (PRIVATE / "paired-editing.jsonl").open("x") as stream:
        for index, case in enumerate(cases):
            source = Path(case["source"])
            data = source.read_bytes()
            if sha256(data).hexdigest() != case["sha256"]:
                raise ValueError(f"Input digest changed for {case['name']}")
            for pair, sequence in enumerate(ORDER, start=1):
                for version in sequence:
                    with TemporaryDirectory(dir=PRIVATE) as folder:
                        if case["mode"] == "check":
                            args = ["--check"]
                        else:
                            args = measure.emit_arguments(Path(folder), bool(measure.EXPORT.search(data)),
                                                          bool(measure.EXTERN.search(data)))
                        result, _ = measure.execute([COMPILERS[version], *args, source], folder)
                    row = {"case": index, "pair": pair, "version": version, "args": args, **result}
                    stream.write(json.dumps(row) + "\n")
                    stream.flush()
                    print(case["name"], case["mode"], pair, version, result["outcome"],
                          *(result[metric] for metric in METRICS), flush=True)


def report():
    plan = json.loads((PRIVATE / "paired-editing-plan.json").read_text())
    rows = [json.loads(line) for line in (PRIVATE / "paired-editing.jsonl").read_text().splitlines()]
    summaries = []
    for index, case in enumerate(plan["cases"]):
        samples = {version: [row for row in rows if row["case"] == index and row["version"] == version]
                   for version in COMPILERS}
        if any(len(sample) != len(ORDER) for sample in samples.values()):
            raise ValueError(f"Incomplete pairs for {case['name']}")
        result = {key: case[key] for key in ("name", "group", "criterion", "mode", "sha256")}
        result["same_outcomes_and_diagnostics"] = all(
            row[field] == case["previous_baseline"][field]
            for sample in samples.values() for row in sample
            for field in ("outcome", "rc", "first_diagnostic", "first_error")
        )
        for metric in METRICS:
            result[metric] = {version: [row[metric] for row in sample]
                              for version, sample in samples.items()}
            result[metric]["median_ratio"] = median(result[metric]["candidate"]) / median(result[metric]["baseline"])
        summaries.append(result)
    with (PRIVATE / "paired-editing-summary.json").open("x") as stream:
        json.dump(summaries, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    if not args.report_only:
        record(freeze())
    report()
