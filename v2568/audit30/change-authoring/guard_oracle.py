"""Independent guard oracle with the unchanged modes from the fixed two-bank evaluator."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE_PATH = HERE.parents[1] / "audit29/owner-audit-4x"
spec = spec_from_file_location("two_bank_fixed_oracle", BASE_PATH/"rig/oracle.py")
base = module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)
frame = base.frame
op = base.operation
QUESTIONS = ("both-banks-written", "b-was-missing", "b-receives-old-a-value",
             "a-record-preserved", "b-receives-old-a-tag")


def guarded(heap, live_state, live, revision, encoded, level):
    _, count, key, options = encoded[:4]
    if count > 3 or key >= 16 or options > 1:
        return base.response(2, 0, revision, 0), revision
    if count == 0:
        return base.response(0, 0, revision, 0), revision
    pair = heap.staged(2)
    if pair is None:
        return base.response(3, 0, revision, 0), revision
    working = [table.copy() for table in live_state]
    replies = []
    changed = set()
    writes = 0
    for slot in range(count):
        command = encoded[4 + 4*slot:8 + 4*slot]
        plan = base.action(working, command)
        replies.append(plan.reply)
        status = plan.reply[0]
        if status != 0:
            if options == 1 and status == 1 and command[0] in base.QUERY:
                continue
            for owners in pair:
                heap.release(owners)
            return base.response(status, len(replies), revision, 0, replies), revision
        base.apply(working, plan.changes)
        changed.update(plan.banks)
        writes += bool(plan.banks)
    before_a = live_state[0].get(key)
    after_a = working[0].get(key)
    after_b = working[1].get(key)
    have_value_pair = before_a is not None and after_b is not None
    conditions = (changed == {0,1}, key not in live_state[1],
                  have_value_pair and before_a[1] == after_b[1],
                  before_a is not None and before_a == after_a,
                  have_value_pair and before_a[0] == after_b[0])
    if not all(conditions[:level]):
        for owners in pair:
            heap.release(owners)
        return base.response(4, len(replies), revision, 0, replies), revision
    for bank, owners in enumerate(pair):
        heap.release(live[bank])
        live[bank] = owners
        live_state[bank] = working[bank]
    revision = (revision + 1) % 256
    return base.response(0, len(replies), revision, writes, replies), revision


def expected(commands, initial, fail, level):
    heap = base.Heap(fail)
    length = len(commands)
    if length > 1024 or length % 16 or len(initial) < length:
        return 2, initial, heap
    if length == 0:
        return 0, initial, heap
    acquired = heap.staged(2)
    if acquired is None:
        return 3, initial, heap
    live = list(acquired)
    state = [{}, {}]
    output = bytearray()
    revision = 0
    for offset in range(0, length, 16):
        chunk = commands[offset:offset+16]
        if chunk[0] == 5:
            result, revision = guarded(heap, state, live, revision, chunk, level)
        else:
            result, revision = base.transact(heap, state, live, revision, chunk)
        output.extend(result)
    heap.release([owner for pair in live for owner in pair])
    assert not heap.live
    return 0, bytes(output)+initial[length:], heap


def corpus():
    yield from ((f"baseline/{name}", data) for name, data in base.frame_corpus().items() if name != "malformed_mode")
    seed = frame(0, op(0,1,2,9))
    prefix = frame(4, op(2,1), op(130,1), options=1)
    probe = prefix + frame(0,op(0,7,11,30)) + frame(4,op(2,1),op(130,1),op(131,2),options=1)
    unrelated = op(0,3,4,14)
    copy = op(128,1,2,9)
    passing = frame(5, unrelated, copy, op(130,1), revision=1)
    selected = {
        "all-pass": seed + passing,
        "missing-criterion-1": seed + frame(5, op(10,1,1),op(130,1),revision=1),
        "missing-criterion-2": seed + frame(0,op(128,1,7,50)) + passing,
        "missing-criterion-3": seed + frame(5, unrelated,op(128,1,2,8),op(130,1),revision=1),
        "missing-criterion-4": seed + frame(5, op(4,1,0,1),copy,op(130,1),revision=1),
        "missing-criterion-5": seed + frame(5, unrelated,op(128,1,7,9),op(130,1),revision=1),
        "a-required-but-missing": frame(5, unrelated,copy,revision=1),
        "b-key-required-but-missing": seed + frame(5, unrelated,op(128,6,7,9),revision=1),
        "stage-read-miss-tolerated": seed + frame(5,op(130,1),unrelated,copy,revision=1,options=1),
        "stage-read-miss-fatal": seed + frame(5,op(130,1),unrelated,copy,revision=1),
        "late-mutation-fatal": seed + frame(5,unrelated,copy,op(129,9),revision=1,options=1),
        "late-slot-invalid": seed + frame(5,unrelated,copy,op(155,9),revision=1),
        "invalid-key": seed + frame(5,unrelated,copy,revision=16),
        "invalid-key-empty": seed + frame(5,revision=16),
        "empty": seed + frame(5,revision=1),
        "invalid-mode": seed + frame(6,unrelated,copy,revision=1),
        "two-guards": seed + passing + passing,
        "rejected-then-current-compare": seed + frame(5,unrelated,op(128,1,2,8),revision=1)
                                          + frame(2,op(4,1,0,1),revision=1),
        "committed-then-stale-compare": seed + passing + frame(2,op(4,1,0,1),revision=1),
        "guard-with-handled-b-owners": seed + frame(5,unrelated,copy,op(131,2),revision=1)
                                       + frame(0,op(132,1,0,1)),
    }
    for name, commands in selected.items():
        yield f"guard/{name}", commands + probe

    rng = Random(300725)
    for row in range(12):
        key, tag, value = rng.randrange(4), rng.randrange(8), rng.randrange(256)
        before = frame(0, op(0,key,tag,value))
        slots = [op(0,5,8,68), op(128,key,tag,value)]
        if row % 3 == 1:
            slots[1] = op(128,key,tag,(value+1) % 256)
        if row % 3 == 2:
            slots.append(op(4,key,0,1))
        rng.shuffle(slots)
        data = before + frame(5,*slots,revision=key) + frame(4,op(2,key),op(130,key),options=1)
        yield f"stratified/{row:02d}", data


def trials(level):
    for name, commands in corpus():
        capacity = len(commands)-1 if name == "baseline/capacity" else min(1060,len(commands)+13)
        initial = bytes([195]) * capacity
        number = max(expected(commands, initial, 0, other)[2].next_id for other in range(1, 6))
        if name.startswith(("baseline/fixed_random_", "stratified/")) or name == "baseline/maximum_64_frames":
            positions = sorted({fault for fault in (0,1,4,5,number//2,number) if fault<=number})
        else:
            positions = range(number+1)
        for point in positions:
            yield name, commands, initial, point
