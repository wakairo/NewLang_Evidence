"""Join the fixed editing and non-editing measurement partitions."""

import argparse
from importlib import import_module
import json
from pathlib import Path


summarize = import_module("summarize-public")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("editing", type=Path)
    parser.add_argument("rest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    baseline = summarize.read(args.baseline)
    editing = summarize.read(args.editing)
    rest = summarize.read(args.rest)
    together = editing | rest
    if (len(editing) != 1420 or len(rest) != 41849 or len(baseline) != 43269
            or len(together) != len(editing) + len(rest) or together.keys() != baseline.keys()):
        raise ValueError("The 1,420 editing and 41,849 other inputs do not partition the baseline")

    for key, old in baseline.items():
        new = together[key]
        for field in ("sha256", "oracle", "declared_main", "declared_export", "declared_extern"):
            if old[field] != new[field]:
                raise ValueError(f"Fixed input metadata differs for {key}: {field}")
    with args.output.open("x") as stream:
        for key in baseline:
            stream.write(json.dumps(together[key], ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
