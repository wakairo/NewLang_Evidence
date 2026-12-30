"""Find one frame-deletion-minimal witness for each matched chronology control."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
from history_oracle import base, corpus, expected

WORK = Path.cwd()
CASES = {
    "current-instead-of-history": "history/old-value-over-qualified-age",
    "ignore-tombstones": "history/deleted-state-at-age1",
    "advance-every-frame": "history/identical-value-write-publishes",
    "record-preview-or-fatal": "history/preview-does-not-count",
    "record-before-late-allocation": "history/late-packet-poison",
}


@dataclass(frozen=True)
class Observation:
    status: int
    output: bytes
    trace: list


def invoke(binary, data, initial, fault):
    proc = subprocess.run([binary,str(fault),data.hex(),initial.hex()],
                          capture_output=True,text=True,check=True,timeout=10)
    payload = json.loads(proc.stdout)
    assert payload["input_matches"] and payload["guards_match"] and not payload["outstanding"]
    return Observation(payload["status"],bytes.fromhex(payload["results"]),payload["trace"])


def check(defect, data, both=False):
    if not data or not any(data[i]==5 for i in range(0,len(data),16)):
        return None
    initial = bytes([195])*(len(data)+13)
    faults = [0]
    if defect == "record-before-late-allocation":
        _,_,_,events,_ = expected(data,initial,0,16)
        late = next((number for name,number,ok in events if name=="late-commit-packet" and ok), None)
        if late is None:
            return None
        faults = [late]
    for fault in faults:
        code,output,heap,_,timeline = expected(data,initial,fault,16,log=True)
        wrong_c = invoke(WORK/f"work-{defect}-c/strict",data,initial,fault)
        if wrong_c.status != code or wrong_c.output == output:
            continue
        guard_positions = [i for i in range(0,len(data),16) if data[i]==5]
        # A suffix guard must expose the polluted journal, not the originating abort itself.
        if defect == "record-before-late-allocation" and not (
            len(guard_positions)>1 and output[guard_positions[0]]==3
            and wrong_c.output[guard_positions[0]]==3
        ):
            continue
        if both:
            wrong_pank = invoke(WORK/f"work-{defect}-pank/strict",data,initial,fault)
            assert wrong_c.output==wrong_pank.output and wrong_c.status==wrong_pank.status
            assert base.trace_steps(wrong_c.trace) == base.trace_steps(wrong_pank.trace)
            true_c = invoke(WORK/"work-d16-c/strict",data,initial,fault)
            true_pank = invoke(WORK/"work-d16-pank/strict",data,initial,fault)
            for good in (true_c,true_pank):
                assert good.status==code and good.output==output and base.trace_steps(good.trace)==base.trace_steps(heap.trace)
        return {
            "fault_position":fault,"guard_choices":timeline,"expected_status":code,
            "frames":[data[i:i+16].hex() for i in range(0,len(data),16)],
            "expected_replies":[output[i:i+16].hex() for i in range(0,len(data),16)],
            "observed_replies":[wrong_c.output[i:i+16].hex() for i in range(0,len(data),16)],
            "ownership_events_differ":base.trace_steps(heap.trace)!=base.trace_steps(wrong_c.trace),
        }
    return None


def smallest(defect, data):
    assert check(defect,data)
    while True:
        for pos in range(0,len(data),16):
            reduced = data[:pos]+data[pos+16:]
            if check(defect,reduced):
                data = reduced
                break
        else:
            return check(defect,data,both=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",nargs="?",type=Path,default=Path.cwd())
    WORK = parser.parse_args().work.resolve()
    sources=dict(corpus())
    witnesses={defect:smallest(defect,sources[case]) for defect,case in CASES.items()}
    print(json.dumps(witnesses,indent=2))
