"""Produce plausible isolated chronology errors from the working references."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True

from history_reference import DEPTHS, once, reference

KINDS = ("current-instead-of-history","ignore-tombstones","advance-every-frame",
         "record-preview-or-fatal","record-before-late-allocation")


def control(arm, depth, kind):
    source = reference(arm,depth)
    if arm=="c":
        if kind==KINDS[0]:
            return once(source,"const uint8_t age = (uint8_t)(key / SLOTS);", "const uint8_t age = 0;")
        if kind==KINDS[1]:
            return once(source,"if (HISTORY_DEPTH == 1)", "if (HISTORY_DEPTH == 1 || tag == 0)")
        if kind==KINDS[2]:
            return once(source,"if (old_tag != tag || (tag != 0 && old_value != value))",
                        "if (old_tag != tag || (tag != 0 && old_value != value) || tag != 0)")
        if kind==KINDS[3]:
            return once(source,"    if (reply->status != OK || frame->mode == PREVIEW) {",
                        "    if (frame->mode == PREVIEW || (frame->mode == ATOMIC && reply->status != OK)) {\n"
                        "        remember_published(&prepared.banks[BANK_A], history, index->live.banks[BANK_A].primary);\n"
                        "    }\n"
                        "    if (reply->status != OK || frame->mode == PREVIEW) {")
        source = once(source,"        uint8_t *pending = calloc(PRIMARY_BYTES, 1);",
                      "        remember_published(&prepared.banks[BANK_A], history, index->live.banks[BANK_A].primary);\n"
                      "        uint8_t *pending = calloc(PRIMARY_BYTES, 1);")
        return once(source,"        remember_published(&prepared.banks[BANK_A], history, pending);\n","")
    if kind==KINDS[0]:
        return once(source,"let age = config@expected / u8(16);","let age = u8(0);")
    if kind==KINDS[1]:
        return once(source,f"u8({depth}) == u8(1) || key >= u8(16)",
                    f"u8({depth}) == u8(1) || key >= u8(16) || old_tag == u8(0)")
    if kind==KINDS[2]:
        return once(source,"if (old_tag != tag || { tag != u8(0) && old_value != value })",
                    "if (old_tag != tag || { tag != u8(0) && old_value != value } || tag != u8(0))")
    if kind==KINDS[3]:
        return once(source,"    if (config@mode != u8(5) || done@status != u8(0)) {\n"
                    "        return done;\n    } else { unit };\n    match try_heap_array",
                    "    if (config@mode == u8(3) || { config@mode == u8(1) && done@status != u8(0) }) {\n"
                    "        capture_pre_frame(old_a, history);\n"
                    "        remember_published(prepared_a, history);\n"
                    "    } else { unit };\n"
                    "    if (config@mode != u8(5) || done@status != u8(0)) {\n"
                    "        return done;\n    } else { unit };\n    match try_heap_array")
    source = once(source,"    } else { unit };\n    match try_heap_array<u8>(usize(32)) {\n        None => {\n            Progress",
                  "    } else { unit };\n    capture_pre_frame(old_a, history);\n"
                  "    remember_published(prepared_a, history);\n"
                  "    match try_heap_array<u8>(usize(32)) {\n        None => {\n            Progress")
    return once(source,"            remember_published(prepared_a, history);\n","")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("depth",type=int,choices=DEPTHS)
    p.add_argument("arm",choices=("c","pank"))
    p.add_argument("kind",choices=KINDS)
    p.add_argument("output",type=Path)
    o=p.parse_args()
    o.output.write_text(control(o.arm,o.depth,o.kind))
