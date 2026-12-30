"""Measure immutable CHECK history and retain every observer response."""
import argparse
import json
from pathlib import Path
import subprocess

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("observer",type=Path)
p.add_argument("evidence",type=Path)
p.add_argument("out",type=Path)
a=p.parse_args()
binary=a.observer.resolve()
ev=a.evidence.resolve()
a.out.mkdir()
plans=json.loads((ev/"oracle.json").read_text())
for name,plan in plans.items():
    source=ev/"inputs"/(name+".nl")
    r=subprocess.run([binary,source],capture_output=True,timeout=45)
    (a.out/(name+".stdout")).write_bytes(r.stdout)
    (a.out/(name+".stderr")).write_bytes(r.stderr)
    assert r.returncode==0 and not r.stderr, (name,r)
    text=r.stdout.decode()
    if plan["check"]["head"]:
        assert "REJECT phase=registration" in text and "rollback=1" in text and "artifact=NULL" in text, text
    else:
        assert "origin_valid=1 custody_valid=1" in text and "failed_pairs=0" in text, text
    if name.startswith("loan-open-"):
        span=text.split("span=",1)[1].split()[0]
        start,end=map(int,span.split("-"))
        assert source.read_bytes()[start:end]==b"donor", (name,span)
    if name=="edge-same-numeric-id":
        assert text.count("self=1 crossed=0 numeric_result_equal=1")==2, text
r=subprocess.run([binary,"--independent",ev/"inputs/edge-same-numeric-id.nl"],
                 capture_output=True,timeout=45)
(a.out/"cross-source.stdout").write_bytes(r.stdout)
(a.out/"cross-source.stderr").write_bytes(r.stderr)
assert r.returncode==0 and not r.stderr and b"INDEPENDENT-CROSS same_numeric=1 crossed=0" in r.stdout,r
print(f"Verified {len(plans)} source observations and two independent matching-ID histories.")
