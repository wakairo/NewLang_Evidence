"""Value-level oracle for two independent checkpoint slots."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HISTORY = Path(__file__).resolve().parent.parent / "history-authoring"
spec = spec_from_file_location("checkpoint_history_oracle", HISTORY / "history_oracle.py")
history = module_from_spec(spec)
sys.modules[spec.name] = history
spec.loader.exec_module(history)
base = history.base
frame, operation = base.frame, base.operation
put, probe, guard = history.put, history.probe, history.guard


class CheckpointIndex(history.Index):
    def __init__(self, heap, owners):
        super().__init__(heap, owners, 16)
        self.slots = [None, None]

    def process(self, encoded):
        mode, count, slot, options = encoded[:4]
        if mode not in (6, 7):
            return super().process(encoded)
        if count or slot >= len(self.slots) or options:
            return base.response(2, 0, self.rev, 0)
        if mode == 6:
            self.slots[slot] = tuple(bank.copy() for bank in self.state)
            return base.response(0, 0, self.rev, 0)
        snapshot = self.slots[slot]
        if snapshot is None:
            return base.response(4, 0, self.rev, 0)
        prepared = self.heap.staged(2)
        if prepared is None:
            return base.response(3, 0, self.rev, 0)
        self.archive(self.state[0], snapshot[0])
        self.state = tuple(bank.copy() for bank in snapshot)
        self.heap.release(owner for bank in self.live for owner in bank)
        self.live = list(prepared)
        self.rev = (self.rev + 1) % 256
        return base.response(0, 0, self.rev, 0)


def expected(commands, initial, fault):
    heap = base.Heap(fault)
    size = len(commands)
    if size > 1024 or size % 16 or len(initial) < size:
        return 2, initial, heap
    if not size:
        return 0, initial, heap
    owners = heap.staged(2)
    if owners is None:
        return 3, initial, heap
    index = CheckpointIndex(heap, owners)
    history_owner = history.acquire(heap, 32 + 16 * 31, index.events, "history")
    if history_owner is None:
        heap.release(owner for bank in owners for owner in bank)
        return 3, initial, heap
    checkpoint_owner = history.acquire(heap, 194, index.events, "checkpoints")
    if checkpoint_owner is None:
        heap.release((history_owner, *(owner for bank in owners for owner in bank)))
        return 3, initial, heap
    output = b"".join(index.process(commands[i:i + 16]) for i in range(0, size, 16))
    heap.release((checkpoint_owner, history_owner, *(owner for bank in index.live for owner in bank)))
    return 0, output + initial[size:], heap


def save(slot):
    return frame(6, revision=slot)


def restore(slot):
    return frame(7, revision=slot)


def put_b(key, value, tag=7):
    return frame(0, operation(128, key, tag, value))


def feedback_cases():
    population = put(1, 10) + put_b(4, 37)
    yield "outer-empty", b"", 12
    yield "outer-short-output", population, len(population) - 1
    yield "outer-misaligned", population + b"\x00", len(population) + 2
    yield "ordinary-modes", population + frame(3, operation(4, 1, 0, 1)) + probe(1, 4), None
    yield "empty-and-invalid-slots", restore(0) + restore(1) + restore(2) + frame(6, options=1), None
    yield "invalid-count", frame(6, operation(0, 1, 2, 3)) + frame(7, operation(0, 1, 2, 3)), None
    yield "save-restore-both-banks", (
        population + save(0) + put(1, 99) + put_b(4, 41) + restore(0) + probe(1, 4)
    ), None
    yield "slot-independence", (
        population + save(0) + put(1, 21) + save(1) + put(1, 32)
        + restore(1) + probe(1) + restore(0) + probe(1)
    ), None
    yield "failed-restore-preserves-live-and-slots", (
        population + save(0) + put(1, 90) + save(1) + put_b(4, 17) + restore(0)
        + probe(1, 4) + restore(1) + probe(1, 4) + restore(0) + probe(1, 4)
    ), None
    yield "restore-adds-history", (
        put(1, 11) + save(0) + put(1, 20) + restore(0) + guard(1, 1, 2, 20) + probe(1)
    ), None


def trials(cases):
    for name, commands, capacity in cases:
        cap = len(commands) + 13 if capacity is None else capacity
        initial = bytes([195]) * cap
        _, _, heap = expected(commands, initial, 0)
        for fault in range(heap.next_id + 1):
            yield name, commands, initial, fault
