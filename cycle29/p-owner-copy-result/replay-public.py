#!/usr/bin/env python3
"""Compare the two entry points and preserve prior C17 output on every refusal."""
import argparse
import re
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("baseline", type=Path)
parser.add_argument("candidate", type=Path)
args = parser.parse_args()
inputs = Path(__file__).resolve().parent / "inputs"
expected = {
    "A2_param_known.nl": "SPAN-ELEMENT-BOUNDS",
    "B4_len_if_ok.nl": "SPAN-ELEMENT-BOUNDS",
    "h06_loop_return_on_failure.nl": "CUSTODY-MATCH-CONTINUATION",
    "h07_two_failure_kinds.nl": "RESULT-MATCH-CONTINUATION",
    "h09_choose_one_close_other.nl": "P8-SIGNATURE-PRECISION",
    "h17_loop_break_on_failure.nl": "CUSTODY-MATCH-CONTINUATION",
    "m1_two_params_close_both.nl": "P8-SIGNATURE-PRECISION",
    "m3_rewrap_relay.nl": "TRANSPORT-DEFINITION-PROFILE",
    "m4_convert_sum.nl": "P8-SIGNATURE-PRECISION",
}

print("input\tcompiler\tmode\texit\tfirst_diagnostic\toutput")
for source in sorted(inputs.glob("*.nl")):
    for version, compiler in (("baseline", args.baseline), ("candidate", args.candidate)):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "output.c"
            sentinel = b"already checked\n"
            output.write_bytes(sentinel)
            for mode, flags in (("check", ["--check"]), ("c17", ["--emit-c17-to", output])):
                result = subprocess.run([compiler.resolve(), *flags, source],
                                        capture_output=True, timeout=20)
                first = re.search(rb"error\([^)]+\)\[([^\]]+)\]", result.stderr)
                code = first[1].decode() if first else "-"
                wanted = expected[source.name]
                if version == "candidate" and source.name.startswith(("m1_", "h06_", "h17_")):
                    wanted = "-"
                assert (result.returncode, code) == (0 if wanted == "-" else 3, wanted)
                retained = output.read_bytes() == sentinel
                assert retained == (wanted != "-" or mode == "check")
                print(source.name, version, mode, result.returncode, code,
                      "retained" if retained else "generated", sep="\t")
