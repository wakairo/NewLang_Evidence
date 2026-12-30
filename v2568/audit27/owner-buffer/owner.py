"""Configure the existing owner-only maintenance and audit runner for this fixture."""
import importlib.util
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "audit26" / "pair" / "owner.py"
spec = importlib.util.spec_from_file_location("fixed_pilot_runner", PRIOR)
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
request_body = pilot.request_body

AUDIT_FORM = (
    "Report as five headings: Defects found; Requirements confirmed; Requirements unconfirmed; "
    "Evidence relied on; Additional audit needed. In each section distinguish what follows from your "
    "source reading and what requires machine evidence. Identify the ownership transfer, both "
    "allocation failures, teardown and the buffer length on every exit. A heading with no "
    "evidence should explicitly say so."
)


def with_audit_form(job, arm, source, candidate=None):
    body = request_body(job, arm, source, candidate)
    if job == "audit":
        body["input"] += "\n\n" + AUDIT_FORM
    return body


def source_for(arm):
    return (HERE / ("base.c" if arm == "c" else "base.nl")).read_text()


if __name__ == "__main__":
    pilot.HERE = HERE
    pilot.STAGE = "V27-Owner-Buffer"
    pilot.CAP = 0.60
    pilot.OUT = 6144
    pilot.request_body = with_audit_form
    pilot.source_for = source_for
    if not any(x == "--out" or x.startswith("--out=") for x in sys.argv[1:]):
        sys.argv.extend(["--out", str(Path.home() / "pank-v27-private")])
    pilot.main()
