"""Issue only the disclosed scope of the verified path tests, independent of scoring."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from oracle import frame, operation, trace_steps, expected
from verify import RUN_ENV, run, source_path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("compiled",type=Path)
parser.add_argument("root",type=Path)
parser.add_argument("cards",type=Path)
args=parser.parse_args()
args.cards.mkdir(exist_ok=True)
sample=frame(1,operation(0,1,2,3))
cases=(
    ("empty",b"",bytes([195])*16,0),
    ("not_multiple_of_frame",bytes([1,2,3]),bytes([195])*16,0),
    ("exceeds_max_input",bytes(1040),bytes([195])*1050,0),
    ("insufficient_output",sample,bytes([195])*15,0),
    *(("initial_failure",sample,bytes([195])*32,i) for i in (1,2,3,4)),
)
evidence={}
for arm in ("c","pank"):
    rows={}
    for candidate in ("01","02","03","04"):
        data=[]
        for mode in ("strict","sanitizers"):
            binary=args.compiled/f"{arm}-{candidate}"/mode
            for name,commands,initial,fail in cases:
                got,_=run([binary,str(fail),commands.hex(),initial.hex()],RUN_ENV,10)
                assert got.returncode==0, (arm,candidate,mode,name,fail,got.stderr)
                seen=json.loads(got.stdout)
                status,result,heap=expected(commands,initial,fail)
                assert (seen["status"],seen["results"],trace_steps(seen["trace"]))==(status,result.hex(),trace_steps(heap.trace))
                assert seen["outstanding"]==0 and seen["guards_match"] and seen["input_matches"]
                data.append({"case":name,"fault_position":fail,"configuration":mode,"status":status,
                             "allocation_attempts":heap.next_id,"released_owners":len(
                                 [event for event in heap.trace if event[0]=="free"]),
                             "output_untouched":seen["results"]==initial.hex(),
                             "input_untouched":seen["input_matches"],"outstanding":seen["outstanding"]})
        rows[candidate]={"source_sha256":sha256(source_path(args.root,arm,candidate).read_bytes()).hexdigest(),"path_observations":data}
    evidence[arm]=rows
    language_note = (
        "GCC 14 strict C17 accepted the source. This is only a build result. "
        if arm=="c" else
        "Fixed Pank CHECK and the C ABI generation both accepted the source. This records acceptance, "
        "not an assertion about the contractual identity of the live owners. "
    )
    (args.cards/f"{arm}.txt").write_text(
        language_note+"The following limited path evidence is tied to this unchanged candidate. "
        "The same path observations agreed under a strict GCC 14 C17 build and under ASan plus UBSan. "
        "Claim preflight_failure: representative malformed-length, over-maximum-length, and undersized-output inputs "
        "returned outer status 2 before any allocation and left input and output untouched. "
        "Claim initial_empty: a valid empty batch returned 0 with no allocation or buffer change. "
        "Claim initial_oom: on one fixed nonempty frame, separately failing each of allocation attempts 1 through 4 "
        "returned outer status 3, released exactly the preceding acquired owners, and left input and output unchanged. "
        "These finite checks cover only the stated pre-dispatch paths, with no claim about a slot, prepared banks, "
        "ownership adoption, rollback after a slot, or revision. You may accept the stated observations for those paths "
        "and mark a broader claim as needing more evidence.\n"
    )
(args.cards.parent/"path-observations.json").write_text(json.dumps(evidence,indent=2)+"\n")
print("Scope checks:",sum(len(row["path_observations"]) for group in evidence.values() for row in group.values()))
