"""Independent command specification and fixed cases for the index exercise."""

import argparse
from dataclasses import dataclass
import json


STAGES = ("before", "after")
OK, NOT_FOUND, INVALID, OUT_OF_MEMORY, CONFLICT = range(5)
PUT, DELETE, GET_KEY, GET_TAG, ADD, SWAP = range(6)
Records = dict[int, tuple[int, int]]  # key -> (tag, value)
Allocation = tuple[str, int, int, bool]
ReleaseGroup = tuple[str, tuple[int, ...]]
ExpectedEvent = Allocation | ReleaseGroup
ObservedEvent = Allocation | tuple[str, int]


@dataclass(frozen=True)
class Case:
    name: str
    commands: bytes
    initial_output: bytes

    @property
    def cap(self) -> int:
        return len(self.initial_output)


@dataclass(frozen=True)
class Expected:
    status: int
    results: bytes
    trace: tuple[ExpectedEvent, ...]

    @property
    def allocation_attempts(self) -> int:
        return sum(event[0] == "calloc" for event in self.trace)


def with_bytes(name: str, commands: bytes, cap: int) -> Case:
    initial = bytes((167 + 37 * i) % 256 for i in range(cap))
    return Case(name, commands, initial)


def with_commands(name: str, *commands: tuple[int, int, int, int], tail: int = 7) -> Case:
    encoded = b"".join(bytes(word) for word in commands)
    return with_bytes(name, encoded, len(encoded) + tail)


def cases(stage: str) -> tuple[Case, ...]:
    if stage not in STAGES:
        raise ValueError(f"Unknown stage {stage!r}")
    dense = (
        [(PUT, key, 15 - key, 17 * key) for key in range(16)]
        + [(GET_KEY, key, 255, 255) for key in range(16)]
        + [(GET_TAG, tag, 255, 255) for tag in range(16)]
        + [(GET_KEY, 16, 0, 0)] * 16
    )
    return (
        with_bytes("empty", b"", 7),
        with_bytes("empty-zero-cap", b"", 0),
        with_bytes("unaligned", bytes((PUT, 0, 0, 1, GET_KEY)), 9),
        with_bytes("oversize", bytes((PUT, 0, 0, 1)) * 65, 267),
        with_bytes("short-output", bytes((PUT, 0, 0, 1)), 3),
        with_commands(
            "no-writes", (255, 0, 0, 0), (PUT, 16, 0, 0), (PUT, 0, 16, 0),
            (DELETE, 15, 255, 255), (GET_KEY, 0, 255, 255), (GET_TAG, 15, 255, 255),
            (GET_TAG, 16, 0, 0), (SWAP, 0, 0, 0), tail=0,
        ),
        with_commands(
            "write-update-delete", (PUT, 0, 0, 0), (GET_KEY, 0, 255, 1),
            (GET_TAG, 0, 255, 1), (PUT, 0, 15, 255), (GET_TAG, 0, 0, 0),
            (GET_TAG, 15, 0, 0), (PUT, 0, 15, 255), (PUT, 15, 8, 128),
            (DELETE, 0, 255, 255), (GET_KEY, 0, 0, 0), (GET_TAG, 15, 0, 0),
            (DELETE, 0, 0, 0), (GET_KEY, 15, 0, 0), (GET_TAG, 8, 0, 0),
        ),
        with_commands(
            "conflicting-tag", (PUT, 1, 3, 11), (PUT, 2, 4, 22),
            (PUT, 15, 0, 255), (PUT, 1, 4, 99), (GET_KEY, 1, 0, 0),
            (GET_KEY, 2, 0, 0), (GET_TAG, 3, 0, 0), (GET_TAG, 4, 0, 0),
            (GET_TAG, 0, 0, 0), (PUT, 2, 3, 44), (GET_KEY, 1, 0, 0),
            (GET_KEY, 2, 0, 0), (GET_TAG, 3, 0, 0), (GET_TAG, 4, 0, 0),
        ),
        with_commands(
            "swap-and-lookups", (PUT, 0, 5, 10), (PUT, 15, 7, 200),
            (SWAP, 0, 15, 255), (GET_KEY, 0, 0, 0), (GET_KEY, 15, 0, 0),
            (GET_TAG, 5, 0, 0), (GET_TAG, 7, 0, 0), (SWAP, 0, 0, 38),
            (SWAP, 1, 1, 1), (SWAP, 0, 1, 0), (SWAP, 16, 15, 0),
            (SWAP, 0, 16, 0), (SWAP, 15, 0, 255), (GET_KEY, 15, 0, 0),
            (GET_TAG, 5, 0, 0), (GET_TAG, 7, 0, 0), (PUT, 1, 5, 111),
            (GET_KEY, 0, 0, 0), (GET_KEY, 1, 0, 0),
        ),
        with_commands("maximum-batch", *dense),
        with_commands(
            "addition-boundary", (PUT, 4, 2, 253), (ADD, 4, 0, 2),
            (GET_KEY, 4, 0, 0), (GET_TAG, 2, 0, 0), (ADD, 4, 0, 1),
            (ADD, 4, 0, 0), (GET_KEY, 4, 0, 0), (ADD, 5, 0, 0),
            (ADD, 16, 0, 1), (ADD, 4, 0, 255), (GET_TAG, 2, 0, 0),
        ),
    )


def failed(status: int) -> bytes:
    return bytes((status, 0, 0, 0))


def record(key: int, fields: tuple[int, int]) -> bytes:
    tag, value = fields
    return bytes((OK, key, tag, value))


def tag_holder(records: Records, tag: int) -> int | None:
    return next((key for key, fields in records.items() if fields[0] == tag), None)


def command_outcome(stage: str, records: Records, command: bytes) -> tuple[bytes, Records | None]:
    op, a, b, value = command
    if op > SWAP or a >= 16 or (op in (PUT, SWAP) and b >= 16):
        return failed(INVALID), None

    if op == PUT:
        holder = tag_holder(records, b)
        if holder is not None and holder != a:
            return failed(CONFLICT), None
        updated = {key: fields for key, fields in records.items() if fields[0] != b}
        updated[a] = (b, value)
        return record(a, updated[a]), updated

    if op == GET_TAG:
        key = tag_holder(records, a)
        if key is None:
            return failed(NOT_FOUND), None
        return record(key, records[key]), None

    if a not in records or (op == SWAP and b not in records):
        return failed(NOT_FOUND), None
    if op == GET_KEY or (op == SWAP and a == b):
        return record(a, records[a]), None

    updated = records.copy()
    if op == DELETE:
        return record(a, updated.pop(a)), updated

    if op == ADD:
        tag, old = records[a]
        if old + value > 255:
            return failed(INVALID), None
        updated[a] = (tag, old + value)
        return record(a, updated[a]), updated

    first_tag, first_value = records[a]
    second_tag, second_value = records[b]
    updated[a] = (second_tag, first_value)
    updated[b] = (first_tag, second_value)
    return record(a, updated[a]), updated


class AllocationTrace:
    def __init__(self, fail_at: int):
        self.fail_at = fail_at
        self.attempts = 0
        self.events: list[ExpectedEvent] = []

    def pair(self) -> tuple[int, int] | None:
        first = self.attempts + 1
        for size in (32, 16):
            self.attempts += 1
            success = self.attempts != self.fail_at
            self.events.append(("calloc", self.attempts, size, success))
            if not success:
                if self.attempts != first:
                    self.events.append(("free", (first,)))
                return None
        return first, self.attempts

    def release(self, pair: tuple[int, int]) -> None:
        self.events.append(("free", pair))


def expected(stage: str, case: Case, fail_at: int = 0, *, old_swap_reply: bool = False,
             reject_exact_add_limit: bool = False) -> Expected:
    if stage not in STAGES or fail_at < 0:
        raise ValueError("Unknown stage or invalid fault index")
    n = len(case.commands)
    if n > 256 or n % 4 or case.cap < n:
        return Expected(INVALID, case.initial_output, ())
    if n == 0:
        return Expected(OK, case.initial_output, ())

    trace = AllocationTrace(fail_at)
    original = trace.pair()
    if original is None:
        return Expected(OUT_OF_MEMORY, case.initial_output, tuple(trace.events))

    records: Records = {}
    output = bytearray(case.initial_output)
    for offset in range(0, n, 4):
        command = case.commands[offset:offset + 4]
        response, updated = command_outcome(stage, records, command)
        if reject_exact_add_limit and command[0] == ADD and updated is not None and response[3] == 255:
            response, updated = failed(INVALID), None
        if updated is not None:
            temporary = trace.pair()
            if temporary is None:
                response = failed(OUT_OF_MEMORY)
            else:
                if old_swap_reply and command[0] == SWAP:
                    key = command[1]
                    response = record(key, records[key])
                records = updated
                if stage == "before":
                    trace.release(temporary)
                else:
                    trace.release(original)
                    original = temporary
        output[offset:offset + 4] = response
    trace.release(original)
    return Expected(OK, bytes(output), tuple(trace.events))


def fault_positions(stage: str, case: Case) -> range:
    """No fault, then each single allocation fault in the fault-free run."""
    return range(1 + expected(stage, case).allocation_attempts)


def assert_trace(wanted: tuple[ExpectedEvent, ...], observed: list[ObservedEvent]) -> None:
    at = 0
    for event in wanted:
        if event[0] == "calloc":
            if at == len(observed) or tuple(observed[at]) != event:
                raise AssertionError(f"trace {at}: expected {event}, got {observed[at:at + 1]}")
            at += 1
        else:
            # Either release order is valid within a pair, within this group only.
            owners = event[1]
            releases = {("free", owner) for owner in owners}
            actual = observed[at:at + len(releases)]
            if len(actual) != len(releases) or {tuple(item) for item in actual} != releases:
                raise AssertionError(f"trace {at}: expected {event}, got {actual}")
            at += len(releases)
    if at != len(observed):
        raise AssertionError(f"trace {at}: unexpected extra events {observed[at:]}")


def exported_cases(stage: str) -> list[dict]:
    exported = []
    for case in cases(stage):
        trials = []
        for fail_at in fault_positions(stage, case):
            outcome = expected(stage, case, fail_at)
            trials.append({"fail_at": fail_at, "status": outcome.status,
                           "results_hex": outcome.results.hex(), "trace": outcome.trace})
        exported.append({"name": case.name, "commands_hex": case.commands.hex(),
                         "initial_output_hex": case.initial_output.hex(), "runs": trials})
    return exported


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES)
    args = parser.parse_args()
    print(json.dumps({"stage": args.stage, "cases": exported_cases(args.stage)}, indent=2))
