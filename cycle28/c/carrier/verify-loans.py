#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys
import tempfile


def run(compiler, source, entrance, output):
    cli = ["--check"] if entrance == "check" else ["--emit-c17-to", str(output)]
    result = subprocess.run([compiler, *cli, str(source)], capture_output=True, text=True)
    trace, other = [], []
    for line in result.stderr.splitlines():
        (trace if line.startswith("DONOR ") else other).append(line)
    return result.returncode, result.stdout, other, trace


def fields(record):
    return dict(field.split("=") for field in record.split()[3:])


base, observer = (str(Path(arg).resolve()) for arg in sys.argv[1:])
here = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    for side in ("local", "relay"):
        for case in ("open", "closed"):
            source = here / "inputs" / f"loan-{case}-{side}.nl"
            for entrance in ("check", "emit"):
                outputs = [Path(tmp) / name for name in ("base.c", "observed.c")]
                for output in outputs:
                    output.write_bytes(b"do not replace\n")
                control, observed = [run(compiler, source, entrance, output)
                                     for compiler, output in zip((base, observer), outputs)]
                assert control[:3] == observed[:3]
                assert outputs[0].read_bytes() == outputs[1].read_bytes()
                first, second, *_ = observed[3]
                assert first.split()[1] == "before"
                before, after = fields(first), fields(second)
                if case == "open":
                    assert observed[0] == 3 and any("[P3-REF-CONFLICT]" in line for line in observed[2])
                    assert second.split()[1] == "rejected" and len(observed[3]) == 2
                    assert before == after and before["loans"]
                    assert all(output.read_bytes() == b"do not replace\n" for output in outputs)
                else:
                    assert observed[0] == 0 and second.split()[1] == "consumed"
                    assert (before["place_live"], after["place_live"], after["current"], after["owner_place"]) == ("1", "0", "0", "0")
                    keys = ("package", "members", "root", "incarnation", "alloc", "domain")
                    assert all(before[key] == after[key] for key in keys)
                print(side, case, entrance, observed[0], sep="\t")
