"""Replay hand-derived public-contract observations against admitted trial binaries."""

from hashlib import sha256
import argparse
import json
from pathlib import Path
import struct
import subprocess


ROOT = Path(__file__).resolve().parent
ENV = {
    "PATH": "/usr/bin:/bin",
    "LC_ALL": "C",
    "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
}


def command(op, *, slot=0, lo=0, hi=0, value=0, tag=0, mode="N"):
    wire = struct.pack("<BBBBBBHH6x", op, slot, lo, hi, value, 0, tag, 0)
    return f"{mode} {wire.hex()}\n"


def reply(status=0, *, key=0, value=0, tag=0, revision=0, aux=0, published=False):
    head = struct.pack("<BBBBHHH", status, key, value, 0, tag, revision, aux)
    return f"{head.hex()}:{int(published)}"


WRAP = [
    (command(1, tag=1), reply()),
    (command(2, lo=0, value=255), reply()),
    (command(3, lo=0, hi=1, value=255), reply()),
    (command(5, lo=0), reply(key=0, value=254)),
    (command(21, lo=0, hi=1, value=254), reply()),
    (command(6, tag=1), reply(tag=1, revision=1, aux=1, published=True)),
    (command(10, slot=255, lo=0), reply(key=0, value=254, revision=1)),
    (command(1, tag=2), reply(revision=1)),
    (command(3, lo=0, hi=1, value=2), reply(revision=1)),
    (command(5, lo=0), reply(2, revision=1)),
    (command(21, lo=0, hi=1, value=0), reply(revision=1)),
    (command(6, tag=2), reply(tag=2, revision=2, aux=2, published=True)),
    (command(10, slot=255, lo=0), reply(2, revision=2)),
]

FINAL_SLOT = [
    (command(1, tag=1), reply()),
    (command(2, lo=31, value=255), reply()),
    *[(command(2, lo=0, value=1), reply()) for _ in range(5)],
    (command(3, lo=31, hi=32, value=255), reply()),
    (command(21, lo=31, hi=32, value=255), reply()),
    (command(5, lo=31), reply(key=31, value=254)),
    (command(2, lo=31, value=31), reply(3)),
    (command(6, tag=1), reply(5)),
    (command(5, lo=31), reply(key=31, value=254)),
    (command(10, slot=255, lo=31), reply(2)),
    (command(15, tag=1), reply(2)),
    (command(7), reply()),
    (command(5, lo=31), reply(2)),
]

SIZE = [(command(index, mode="A"), "abi") for index in range(4)]


def run(output_root):
    pinned = json.loads((ROOT / "source-index.json").read_text())["trials"]
    groups = {"wrap-and-ordered-expect": WRAP, "last-slot-and-failed-commit": FINAL_SLOT,
              "size-rejection": SIZE}
    results = []
    for candidate in ("27", "29", "52"):
        run_root = output_root / f"public-{candidate}"
        sha = sha256((run_root / "ledger.nl").read_bytes()).hexdigest()
        if sha != pinned[candidate]["candidate_sha256"]:
            raise ValueError(f"trial {candidate} source pin mismatch")
        for mode in ("strict", "sanitizers"):
            binary = run_root / mode
            for case, events in groups.items():
                data = "".join(item[0] for item in events)
                expected = [item[1] for item in events]
                proc = subprocess.run([binary], input=data, capture_output=True, text=True,
                                      timeout=20, env=ENV)
                observed = proc.stdout.splitlines()
                matches = observed == expected and proc.returncode == 0 and not proc.stderr
                results.append({"candidate_sha256": sha, "trial": int(candidate), "mode": mode,
                                "case": case, "input": data, "returncode": proc.returncode,
                                "expected": expected, "observed": observed, "stderr": proc.stderr,
                                "matches": matches})
    (output_root / "witness-results.json").write_text(json.dumps(results, indent=2) + "\n")
    if not all(row["matches"] for row in results):
        raise SystemExit("an independent contract witness did not match")
    print(f"{len(results)} runs, {sum(len(row['expected']) for row in results)} observations matched")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output_root", type=Path, nargs="?", default=ROOT)
    run(cli.parse_args().output_root)
