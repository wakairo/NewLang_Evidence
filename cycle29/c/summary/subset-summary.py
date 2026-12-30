#!/usr/bin/env python3
"""Generate/check conditional ownership contracts for one closed syntax profile."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

TYPE = "HeapArray<u8>"
HEADER = (
    r"sum (?P<sum>\w+) \{ (?P<same>\w+)\(HeapArray<u8>\), "
    r"(?P<more>\w+)\(HeapArray<u8>\), \} "
    r"fn (?P<fn>\w+)\((?P<old>\w+): HeapArray<u8>, (?P<len>\w+): usize\) -> (?P=sum) "
)
BODY = (
    r"\{ match try_heap_array<u8>\((?P=len)\) \{ "
    r"None => \{ (?P=sum)::(?P=same)\((?P=old)\) \}, "
    r"Some\((?P<fresh>\w+)\) => \{ release_heap\((?P=old)\); "
    r"(?P=sum)::(?P=more)\((?P=fresh)\) \}, \} \}"
)
CALLER = (
    r"fn main\(\) -> unit \{ match try_heap_array<u8>\(usize\((?P<old_n>\d+)\)\) \{ "
    r"None => \{ unit \}, Some\((?P<owner>\w+)\) => \{ "
    r"match (?P<fn>\w+)\((?P=owner), usize\((?P<new_n>\d+)\)\) \{ (?P<arms>.+) \} \}, \} \}"
)
ARM = (
    r"(?P<tag>\w+)\((?P<data>\w+)\) => \{ "
    r"(?:let \w+ = loan_read\((?P=data)\) \{ \|(?P<ref>\w+)\| "
    r"let (?P<span>\w+) = array_span\((?P=ref)\); read\(element\((?P=span), "
    r"usize\((?P<i>\d+)\)\)\) \}; )?"
    r"release_heap\((?P=data)\) \}\s*,\s*"
)
FORMAT = "pank-lab-conditional-owner/1"


def normalize(body):
    return " ".join(body.split())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def scan_definition(path):
    return re.fullmatch(HEADER + BODY, normalize(path.read_text()))


def generate(args):
    match = scan_definition(args.source)
    if not match:
        raise ValueError("definition falls outside the one-allocation grammar")
    names = match.groupdict()
    if len({names[key] for key in ("old", "fresh", "len")}) != 3 or names["same"] == names["more"]:
        raise ValueError("ambiguous binding or variant")
    cli = args.compiler.resolve()
    check = subprocess.run([cli, "--check", args.source], capture_output=True, text=True)
    if check.returncode:
        raise ValueError("compiler refused producer: " + check.stderr.strip())
    record = {
        "format": FORMAT, "function": names["fn"], "result": names["sum"], "carrier": TYPE,
        "body_sha256": digest(args.source), "compiler_sha256": digest(cli),
        "cases": [
            {"tag": names["same"], "when": "allocation_failure", "origin": "actual0",
             "length": "actual0.length", "ends": [], "receiver_must_end": True},
            {"tag": names["more"], "when": "allocation_success", "origin": "fresh",
             "length": "actual1", "ends": ["actual0"], "receiver_must_end": True}
        ]
    }
    args.output.write_text(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
    print(f"serialized\t{args.output.stat().st_size} bytes")


def checked_cases(record):
    if record["format"] != FORMAT or record["carrier"] != TYPE:
        raise ValueError("unsupported format or carrier")
    cases = record["cases"]
    if len(cases) != 2 or len({case["tag"] for case in cases}) != 2:
        raise ValueError("incomplete or ambiguous exit states")
    for case in cases:
        if case["receiver_must_end"] is not True:
            raise ValueError("unknown result obligation")
    expected = {
        "allocation_failure": ("actual0", "actual0.length", []),
        "allocation_success": ("fresh", "actual1", ["actual0"]),
    }
    actual = {case["when"]: (case["origin"], case["length"], case["ends"]) for case in cases}
    if actual != expected:
        raise ValueError("missing or contradictory origin/length/obligation")
    return {case["tag"]: case for case in cases}


def check_caller(args):
    if digest(args.summary) != args.expected_record:
        raise ValueError("summary identity differs from the pinned compiler export")
    record = json.loads(args.summary.read_text())
    caller = re.fullmatch(CALLER, normalize(args.source.read_text()))
    if not caller or record["function"] != caller["fn"]:
        raise ValueError("call falls outside the profile")
    cases = checked_cases(record)
    length = {"actual0.length": int(caller["old_n"]), "actual1": int(caller["new_n"])}
    if min(length.values()) < 1 or max(length.values()) > (1 << 64) - 1:
        raise ValueError("unsupported allocation size")
    arms = caller["arms"]
    seen = set()
    while arms:
        arm = re.match(ARM, arms)
        if not arm or arm["tag"] in seen or arm["tag"] not in cases:
            raise ValueError("unrecognized, duplicate, or omitted outcome")
        seen.add(arm["tag"])
        n = length[cases[arm["tag"]]["length"]]
        if arm["i"] is not None and not 0 <= int(arm["i"]) < n:
            raise ValueError(f"{arm['tag']}: index {arm['i']} is not below {n}")
        arms = arms[arm.end():].lstrip()
    if seen != set(cases):
        raise ValueError("caller omits a reachable outcome")
    print("accepted\tlength, origin, and one release per reachable result")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    producer = sub.add_parser("generate")
    producer.add_argument("compiler", type=Path)
    producer.add_argument("source", type=Path)
    producer.add_argument("output", type=Path)
    consumer = sub.add_parser("check")
    consumer.add_argument("summary", type=Path)
    consumer.add_argument("expected_record")
    consumer.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        (generate if args.command == "generate" else check_caller)(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"rejected\t{error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
