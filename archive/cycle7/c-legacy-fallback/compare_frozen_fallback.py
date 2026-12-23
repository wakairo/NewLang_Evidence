#!/usr/bin/env python3
"""Compare two completed measurements of the same existing frozen records."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys


def load_rows(directory):
    with (directory / "results.tsv").open(newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def log_digests(directory):
    return {file.name: sha256(file.read_bytes()).hexdigest()
            for file in (directory / "logs").iterdir()}


def main():
    enabled, disabled, output = (Path(argument) for argument in sys.argv[1:])
    enabled_rows = load_rows(enabled)
    disabled_rows = load_rows(disabled)
    identity = ("ordinal", "seed", "expected", "oracle_kinds", "source_sha256",
                "assertions_in_positive_source")
    if len(enabled_rows) != 4000 or len(disabled_rows) != 4000:
        raise ValueError("Expected all 4,000 frozen rows")
    changes = []
    outcome_changes = Counter()
    checks_equal = 0
    c17_equal = 0
    native_equal = 0
    for before, after in zip(enabled_rows, disabled_rows, strict=True):
        if any(before[field] != after[field] for field in identity):
            raise ValueError(f"Mismatched frozen input {before['seed']}")
        if before["check_rc"] and all(before[field] == after[field]
                                      for field in ("check_rc", "check_kind", "check_diag")):
            checks_equal += 1
        if before["emitted_c17_sha256"] and before["emitted_c17_sha256"] == after["emitted_c17_sha256"]:
            c17_equal += 1
        if before["native_rc"] == after["native_rc"] == "0":
            native_equal += 1
        if before["outcome"] != after["outcome"]:
            outcome_changes[(before["outcome"], after["outcome"])] += 1
        for field in before:
            if before[field] != after[field]:
                changes.append((before["seed"], before["expected"], field, before[field], after[field]))

    enabled_logs = log_digests(enabled)
    disabled_logs = log_digests(disabled)
    differing_logs = [(name, enabled_logs.get(name, ""), disabled_logs.get(name, ""))
                      for name in sorted(enabled_logs.keys() | disabled_logs.keys())
                      if enabled_logs.get(name) != disabled_logs.get(name)]
    output.mkdir()
    write_table(output / "field-differences.tsv", ("seed", "expected", "field", "enabled", "disabled"), changes)
    write_table(output / "log-differences.tsv", ("name", "enabled_sha256", "disabled_sha256"), differing_logs)

    report = {
        "check_rows_with_equal_status_and_first_diagnostic": checks_equal,
        "nonempty_emitted_c17_with_equal_digest": c17_equal,
        "native_exit_zero_in_both_configurations": native_equal,
        "changed_rows": len({item[0] for item in changes}),
        "changed_result_fields": len(changes),
        "changed_raw_log_files": len(differing_logs),
        "outcome_changes": [{"before": old, "after": new, "count": count}
                            for (old, new), count in outcome_changes.items()],
        "runs": {},
    }
    for label, directory in (("enabled", enabled), ("disabled", disabled)):
        metadata = json.loads((directory / "summary.json").read_text())
        report["runs"][label] = {
            "outcomes": metadata["observed_outcomes"],
            "compiler_sha256": metadata["compiler_sha256"],
            "assertions": metadata["source_assertions_in_native_passes"],
            "measurement_sha256": sha256((directory / "results.tsv").read_bytes()).hexdigest(),
            "timing": json.loads((directory / "process-time-summary.json").read_text()),
        }
    (output / "comparison.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


def write_table(path, columns, rows):
    with path.open("x", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
