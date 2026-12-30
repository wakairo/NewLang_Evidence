#!/usr/bin/env python3
"""Log the classified seal path immediately before BODY commit."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) / "src" / "semantic_check.c"
text = path.read_text()
anchor = """    nl_h_custody_commit(caller->artifact, body.artifact, NL_CUSTODY_BODY,
                        count);
    nl_h_origin_take_body(caller->artifact, body.artifact, call_id, count);"""
probe = r'''
    fprintf(stderr, "CALL-RESULT at=%zu node=%zu entry=%d symbolic=%d:%d "
            "world=%d control=%d predicate=%d reads=%d other=%d world-seal=%d\n",
            call_span.start_byte, (size_t)call_id, entry_body,
            body.symbolic_domains != 0, body.symbolic_owner_values != 0,
            result_world, ordinary_control, predicate_result, scalar_h_read,
            widening_result || scalar_unit_result || current_result ||
                quantity_result || nominal_result || five_tail_writer ||
                array_update_result || grant_result,
            result_world || ordinary_control || (quantity_result && entry_body) ||
                array_update_result || nominal_result || grant_result);
'''
assert text.count(anchor) == 1
path.write_text(text.replace(anchor, probe + anchor))
