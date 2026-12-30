#!/usr/bin/env python3
"""Count classified BODY commits observed on ordinary F controls."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
base, observer = [str(Path(arg).resolve()) for arg in sys.argv[1:]]
cases = ("loan-closed-local", "loan-closed-relay", "edge-true", "edge-false",
         "edge-return-true", "edge-return-false", "edge-same-numeric-id")
print("case\tentrance\texit\tcommits\tconcrete-world-eligible\tprofiles")
with tempfile.TemporaryDirectory() as temporary:
    for case in cases:
        source = str(root / "inputs" / (case + ".nl"))
        for entrance in ("check", "emit"):
            procs = []
            for i, compiler in enumerate((base, observer)):
                output = Path(temporary) / str(i)
                output.write_bytes(b"keep\n")
                mode = ["--check"] if entrance == "check" else ["--emit-c17-to", str(output)]
                proc = subprocess.run([compiler, *mode, source], capture_output=True, text=True)
                procs.append((proc, output.read_bytes()))
            (control, base_c), (checked, checked_c) = procs
            lines = checked.stderr.splitlines()
            assert (control.returncode, control.stdout, base_c) == (checked.returncode, checked.stdout, checked_c)
            assert control.stderr.splitlines() == [line for line in lines if not line.startswith(("DONOR ", "CALL-RESULT "))]
            profiles = Counter(" ".join(line.split()[3:]) for line in lines if line.startswith("CALL-RESULT "))
            concrete = sum(count for profile,count in profiles.items() if "symbolic=0:0" in profile and "world-seal=1" in profile)
            description = "; ".join(f"{profile} ({count})" for profile,count in sorted(profiles.items()))
            print(case, entrance, control.returncode, sum(profiles.values()), concrete, description, sep="\t")
