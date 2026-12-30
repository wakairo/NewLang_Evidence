#!/usr/bin/env python3
"""Compare the read-only owner trace against ordinary CHECK and C17."""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
base, observer = [str(Path(path).resolve()) for path in sys.argv[1:]]
statuses = {"edge-consumed-false": 3, "edge-mixed-backings": 3}
signature = rb"(?m)^( \* newlangc [^\n]*, sources sha256:)[a-f0-9]{64}$"
print("source", "entrance", "status", "permission_inputs", "permission_accepted", "choice_arm", "choice_replay", sep="\t")
with tempfile.TemporaryDirectory() as temporary:
    for source in sorted((here / "inputs").glob("*.nl")):
        for entry in ("check", "c17"):
            results = []
            for cli, leaf in ((base, "base.c"), (observer, "observed.c")):
                output = Path(temporary) / leaf
                output.write_bytes(b"preserve\n")
                options = ["--check"] if entry == "check" else ["--emit-c17-to", output]
                process = subprocess.run([cli, *options, str(source)], capture_output=True, text=True)
                results.append((process, output.read_bytes()))
            (normal, original), (observed, generated) = results
            proof = observed.stderr.splitlines()
            trace = [line for line in proof if line.startswith("CHOSEN-OWNER ")]
            ordinary_stderr = [line for line in proof if not line.startswith(("SPAN-", "CHOSEN-OWNER "))]
            assert normal.returncode == observed.returncode == statuses.get(source.stem, 0)
            assert normal.stderr.splitlines() == ordinary_stderr and normal.stdout == observed.stdout
            assert re.sub(signature, b"", original, count=1) == re.sub(signature, b"", generated, count=1)
            if entry == "check" or normal.returncode:
                assert original == generated == b"preserve\n"
            counts = Counter(line.split()[1] for line in trace)
            print(source.stem, entry, observed.returncode, counts["permission-input"],
                  counts["permission-accepted"], counts["arm"], counts["replay"], sep="\t")
