"""Run the same machine phases on historical guard sources without API use."""
import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import history_oracle as oracle
import history_reference as data

spec = importlib.util.spec_from_file_location("prior_machine", data.FIXTURE/"machine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
engine.expected = lambda *args:oracle.expected(*args)[:3]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("depth",type=int,choices=data.DEPTHS)
    p.add_argument("arm",choices=("c","pank"))
    p.add_argument("out",type=Path)
    p.add_argument("--compiler",type=Path)
    p.add_argument("--candidate",type=Path)
    p.add_argument("--case-filter",type=re.compile)
    args = p.parse_args()
    if args.arm=="pank" and not args.compiler:
        p.error("Pank uses fixed --compiler.")
    engine.trials = lambda depth: (row for row in oracle.trials(depth) if not args.case_filter
                                   or args.case_filter.search(row[0]))
    source = args.candidate.read_bytes() if args.candidate else data.reference(args.arm,args.depth).encode()
    directory = args.out.resolve()
    compiler = args.compiler.resolve() if args.compiler else None
    result = engine.evaluate(source,directory,args.arm,args.depth,compiler)
    result["baseline_sha256"] = sha256(data.prior.reference(args.arm,5).encode()).hexdigest()
    result["source_lines"] = len(source.splitlines())
    (directory/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    image = {section:(value["matched"],value["observations"]) for section,value in result["phases"].items()
             if section.endswith("-observations")}
    print(json.dumps({"depth":args.depth,"language":args.arm,"passed":result["passed"],
                      "earliest":result["machine_stopped_at"],"phases":image}))
    return 0 if result["passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
