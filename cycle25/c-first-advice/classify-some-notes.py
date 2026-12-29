import argparse
from collections import Counter
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess


SEARCH_NOTES = (
    "note: the rest of ",
    "note: the search for more refusals stopped here",
    "note: found after assuming ",
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("comparison", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.comparison.open() as file:
        sampled = [row for row in csv.DictReader(file, delimiter="\t")
                   if row["some_advice"] == "True" and row["candidate_advice"] == "False"]

    def classify(row):
        source = args.inputs / (row["input"] + ".nl")
        result = subprocess.run(
            [args.baseline, "--errors=some", "--check", source],
            capture_output=True, text=True, errors="replace", timeout=90,
        )
        notes = [line for line in result.stderr.splitlines()[:3] if line.startswith("note:")]
        if not notes:
            kind = "no_note_in_first_three_lines"
        elif all(line.startswith(SEARCH_NOTES) for line in notes):
            kind = "search_status_only"
        else:
            kind = "other_note"
        return (row["input"], row["base_code"], kind, "\n".join(notes))

    with ThreadPoolExecutor(max_workers=2) as executor:
        classified = list(executor.map(classify, sampled))
    with args.output.open("w", newline="") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(("input", "first_code", "kind", "old_some_note"))
        writer.writerows(classified)
    print(len(classified), dict(Counter(row[2] for row in classified)))


if __name__ == "__main__":
    main()
