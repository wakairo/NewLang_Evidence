"""Check that candidate 04 changes only SWAP replies in either language."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
from oracle import GET_KEY, GET_TAG, PUT, SWAP, assert_trace, cases, expected, fault_positions, with_commands


def focused():
    exchanges = ((PUT, 0, 5, 10), (PUT, 15, 7, 200), (SWAP, 0, 15, 0))
    lookups = tuple((op, index, 0, 0) for op in (GET_KEY, GET_TAG) for index in range(16))
    return (
        with_commands("all-lookups-after-swap", *exchanges, *lookups),
        with_commands("all-lookups-after-swap-back", *exchanges, (SWAP, 15, 0, 0), *lookups),
    )


def observe(binary, case, failure):
    command = [binary, str(failure), case.commands.hex(), case.initial_output.hex()]
    env = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")
    run = subprocess.run(command, text=True, capture_output=True, env=env, timeout=30, check=True)
    return json.loads(run.stdout)


def valid(language, observed, case, failure, right, faulty):
    example = f"{language}, {case.name}, allocation failure {failure}"
    if (observed["status"], observed["input_matches"], observed["guards_match"], observed["outstanding"]) != (
        right.status, True, True, 0
    ):
        raise ValueError(f"{example}: status, guards, input or live allocations differ")
    try:
        assert_trace(right.trace, observed["trace"])
    except AssertionError as error:
        raise ValueError(f"{example}: {error}") from error
    results = bytes.fromhex(observed["results"])
    if len(results) != len(faulty.results):
        raise ValueError(f"{example}: result size differs")
    for offset, (actual, wanted) in enumerate(zip(results, faulty.results, strict=True)):
        if actual != wanted:
            op = case.commands[(offset // 4) * 4] if offset < len(case.commands) else "padding"
            raise ValueError(f"{example}: command {offset // 4 + 1}, operation {op}, byte {offset % 4}, got {actual}, expected {wanted}")
    return results


def compare(c_binary, pank_binary):
    pairs = Counter()
    incorrect_swaps = 0
    observer = {}
    for case in (*cases("after"), *focused()):
        for failure in fault_positions("after", case):
            normal = expected("after", case, failure)
            faulty = expected("after", case, failure, old_swap_reply=True)
            differences = [i for i, (old, new) in enumerate(zip(normal.results, faulty.results, strict=True)) if old != new]
            if any(i >= len(case.commands) or i % 4 != 2 or case.commands[i - 2] != SWAP for i in differences):
                raise ValueError("The independent response oracle changed a non-SWAP-tag byte")
            c = valid("C", observe(c_binary, case, failure), case, failure, normal, faulty)
            pank = valid("Pank", observe(pank_binary, case, failure), case, failure, normal, faulty)
            if c != pank:
                raise ValueError(f"The language pair diverges in {case.name}, allocation failure {failure}")
            pairs["focused" if case.name.startswith("all-lookups-") else "fixed"] += 1
            incorrect_swaps += len(differences)
            if case.name.startswith("all-lookups-") and not failure:
                observer[case.name] = {
                    "reply_tag_byte_changes": [{"command": i // 4 + 1, "correct": normal.results[i],
                                                 "C": c[i], "Pank": pank[i]} for i in differences],
                    "lookup_responses": len(case.commands) // 4 - (4 if case.name.endswith("back") else 3),
                    "live_owner_and_guard_trace_matches_normal": True,
                }
    return {"matched_pairs": dict(pairs), "wrong_swap_tag_bytes_only": incorrect_swaps,
            "fault_free_focused": observer}


def compare_other_candidates(output, mode):
    counts = {}
    for number, stage, reject_exact_limit in (("01", "after", True), ("02", "after", False), ("03", "before", False)):
        count = 0
        for case in cases("after"):
            for failure in fault_positions("after", case):
                truth = expected(stage, case, failure, reject_exact_add_limit=reject_exact_limit)
                for language in ("C", "Pank"):
                    binary = output / f"variants-{number}-{language}" / f"run-{mode}"
                    valid(language, observe(binary, case, failure), case, failure, truth, truth)
                count += 1
        counts[number] = count
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="output directory created by verify.py")
    args = parser.parse_args()
    rows = {}
    for variant in ("strict", "sanitizers"):
        rows[variant] = compare(args.output / "variants-04-C" / f"run-{variant}",
                                args.output / "variants-04-Pank" / f"run-{variant}")
        rows[variant]["other_candidate_matched_pairs"] = compare_other_candidates(args.output, variant)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
