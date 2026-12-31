"""Fixed CLIs for functional comparisons of both revisions."""
import argparse
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys

LIMIT = 16


def expected(revision, in_len, out_len, start, count, threshold, capacity, source):
    answer = bytearray([167] * 32)
    if in_len != LIMIT or out_len != LIMIT or capacity > LIMIT:
        return -1, answer.hex(), source.hex()
    if revision == 1:
        if start > LIMIT or count > LIMIT - start:
            return -1, answer.hex(), source.hex()
        stream = source[start:start + count]
    else:
        if start >= LIMIT or count > LIMIT:
            return -1, answer.hex(), source.hex()
        stream = (source[:LIMIT] * 2)[start:start + count]
    picked = [x for x in stream if x >= threshold]
    if revision == 2:
        picked = list(dict.fromkeys(picked))
    if len(picked) > capacity:
        return -2, answer.hex(), source.hex()
    answer[:len(picked)] = bytes(picked)
    return len(picked), answer.hex(), source.hex()


def cases(seed):
    rng = random.Random(seed)
    selections = [(0, 0), (0, 16), (7, 15), (15, 2), (15, 16), (16, 0), (17, 0), (255, 255)]
    for il, ol, start_count, cap in product((0, 15, 16, 32), (0, 16, 17, 32), selections, (0, 4, 16, 17)):
        start, count = start_count
        source = bytes(rng.choice((0, 1, 11, 128, 255)) for _ in range(32))
        yield il, ol, start, count, rng.choice((0, 1, 128, 255)), cap, source
    for _ in range(256):
        source = bytes(rng.randrange(16) if rng.randrange(2) else rng.randrange(256) for _ in range(32))
        yield 16, 16, rng.randrange(17), rng.randrange(17), rng.randrange(256), rng.randrange(17), source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", type=int, choices=(1, 2))
    parser.add_argument("executable", type=Path)
    secret = parser.add_mutually_exclusive_group()
    secret.add_argument("--sealed", type=Path)
    secret.add_argument("--sealed-from-stdin", action="store_true")
    secret.add_argument("--freeze", type=Path)
    args = parser.parse_args()
    if args.freeze:
        rng = random.SystemRandom()
        fixed = list(cases(rng.randrange(2**64)))
        args.freeze.write_text(json.dumps([[*r[:-1], r[-1].hex()] for r in fixed]) + "\n")
        return
    sealed_run = args.sealed is not None or args.sealed_from_stdin
    if sealed_run:
        raw = sys.stdin.buffer.read() if args.sealed_from_stdin else args.sealed.read_bytes()
        fixed = [(*r[:-1], bytes.fromhex(r[-1])) for r in json.loads(raw)]
    else:
        fixed = list(cases(31082413))
    given = "".join(" ".join(map(str, r[:-1])) + " " + r[-1].hex() + "\n" for r in fixed)
    completed = subprocess.run([args.executable.resolve()], input=given, timeout=30, capture_output=True, text=True)
    observed = completed.stdout.splitlines()
    expected_lines = [" ".join(map(str, expected(args.revision, *r))) for r in fixed]
    mismatches = [i for i, value in enumerate(expected_lines) if i >= len(observed) or observed[i] != value]
    okay = completed.returncode == 0 and not mismatches and len(observed) == len(fixed)
    report = {"passed": okay, "cases": len(fixed), "matched": len(fixed) - len(mismatches),
              "returncode": completed.returncode}
    if not okay and not sealed_run:
        report["cases_disagree"] = mismatches[:3]
        report["diagnostic"] = completed.stderr[:1000]
    print(json.dumps(report))
    raise SystemExit(0 if okay else 1)


if __name__ == "__main__":
    main()
