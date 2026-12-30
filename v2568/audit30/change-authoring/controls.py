"""Record witness pairs for each single missing criterion without running a model."""
from pathlib import Path
import argparse
import json

from guard_oracle import QUESTIONS, corpus, expected


def witnesses():
    scenarios = dict(corpus())
    records = []
    for level,criterion in enumerate(QUESTIONS,1):
        name = f"guard/missing-criterion-{level}"
        commands = scenarios[name]
        output = bytes([195])*(len(commands)+13)
        # Stage zero excludes the guard; mode 5 with no criteria would update the owner pair.
        _, older, old_heap = expected(commands,output,0,level-1)
        _, current, updated_heap = expected(commands,output,0,level)
        frames = [i for i in range(0,len(commands),16) if commands[i] == 5]
        offset, = frames
        assert older[offset] == 0 and current[offset] == 4
        assert older[offset+1] == current[offset+1]
        assert older[offset+4:offset+16] == current[offset+4:offset+16]
        assert old_heap.trace != updated_heap.trace
        records.append({
            "scenario":name, "criterion":criterion, "level":level, "candidate_condition_count":level-1,
            "commands_hex":commands.hex(),"guard_offset":offset,"fault_position":0,
            "without_criterion_guard_header_hex":older[offset:offset+4].hex(),
            "with_criterion_guard_header_hex":current[offset:offset+4].hex(),
            "attempted_replies_hex":current[offset+4:offset+16].hex(),
            "without_criterion_first_read_hex":older[offset+16:offset+32].hex(),
            "with_criterion_first_read_hex":current[offset+16:offset+32].hex(),
            "owner_trace_differs":True,
        })
    return records


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    args.output.write_text(json.dumps(witnesses(),indent=2)+"\n")
