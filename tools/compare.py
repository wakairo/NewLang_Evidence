"""Compare stable replay results without elapsed times or absolute paths."""
import json
from pathlib import Path
import sys


def stable_row(row):
    def entrance(name):
        value = row.get(name, {})
        return (value.get("exit"), value.get("first"))

    return (row["input_sha256"], row["match"], entrance("check"),
            entrance("emit"), entrance("absent_emit"),
            row.get("preserved"), row.get("absent_preserved"),
            row.get("output_sha256"), entrance("build-O0"), entrance("build-O2"),
            {name: (result["exit"], result["trace"], result["match"])
             for name, result in row.get("native", {}).items()})


def stable_set(path):
    return {name: stable_row(row)
            for name, row in json.loads(Path(path).read_text()).items()}


if __name__ == "__main__":
    archived, replay = map(stable_set, sys.argv[1:])
    if archived != replay:
        for name in sorted(archived.keys() | replay.keys()):
            if archived.get(name) != replay.get(name):
                print(name, archived.get(name), replay.get(name), sep="\n")
        raise SystemExit(1)
    print(f"Matched {len(replay)} inputs and all recorded diagnoses, outputs and executions.")
