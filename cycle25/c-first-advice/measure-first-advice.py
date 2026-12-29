import argparse
import concurrent.futures
import csv
import pathlib
import re
import subprocess
import time


def run(compiler, source, *options):
    started = time.monotonic()
    completed = subprocess.run(
        [compiler, *options, "--check", source],
        capture_output=True, text=True, errors="replace", timeout=90,
    )
    seconds = time.monotonic() - started
    lines = completed.stderr.splitlines()
    first = lines[0] if lines else ""
    code = re.search(r"error\([^)]*\)\[([^]]+)\]", first)
    return {
        "exit": completed.returncode,
        "first": first,
        "code": code.group(1) if code else "",
        "advice": any(line.startswith("note:") for line in lines[:3]),
        "notes": "\n".join(line for line in lines if line.startswith("note:")),
        "seconds": f"{seconds:.6f}",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=pathlib.Path)
    parser.add_argument("candidate", type=pathlib.Path)
    parser.add_argument("inputs", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    sources = sorted(args.inputs.glob("*.nl"))

    def measure(source):
        old = run(args.baseline, source)
        new = run(args.candidate, source)
        extra = run(args.baseline, source, "--errors=some") if old["exit"] == 3 else None
        compared = ("exit", "first")
        return {
            "input": source.stem,
            "exit_and_first_equal": all(old[k] == new[k] for k in compared),
            **{f"base_{k}": v for k, v in old.items()},
            **{f"candidate_{k}": v for k, v in new.items()},
            "some_advice": extra["advice"] if extra else "",
            "some_seconds": extra["seconds"] if extra else "",
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        rows = list(executor.map(measure, sources))
    with args.output.open("w", newline="") as output:
        writer = csv.DictWriter(output, rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    refused = [row for row in rows if row["base_exit"] == 3]
    differences = sum(not row["exit_and_first_equal"] for row in rows)
    print(f"unique inputs {len(rows)}; default verdict and first-line differences {differences}")
    for arm in ("base", "candidate", "some"):
        advice = sum(row[f"{arm}_advice"] for row in refused)
        seconds = sum(float(row[f"{arm}_seconds"]) for row in refused)
        print(f"{arm} first advice: {advice}/{len(refused)}; sum of subprocess seconds {seconds:.2f}")
    print("changed diagnostic codes:", " ".join(sorted({
        row["base_code"] for row in refused if row["base_notes"] != row["candidate_notes"]
    })))
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
