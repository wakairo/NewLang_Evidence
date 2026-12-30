"""State-machine oracle independent of the C and Pank implementations."""
from dataclasses import dataclass, field
from random import Random


def error(status):
    return (status, 0, 0, 0)


def record(key, entry):
    tag, value = entry
    return (0, key, tag, value)


@dataclass
class Heap:
    fail: int
    trace: list = field(default_factory=list)
    next_id: int = 0
    live: set = field(default_factory=set)
    peak: int = 0

    def release(self, ids):
        for owner in ids:
            self.live.remove(owner)
            self.trace.append(("free", owner))

    def staged(self, count):
        output = []
        for size in (32, 16) * count:
            self.next_id += 1
            ok = self.next_id != self.fail
            self.trace.append(("calloc", self.next_id, size, ok))
            if not ok:
                self.release(output)
                return None
            output.append(self.next_id)
            self.live.add(self.next_id)
            self.peak = max(self.peak, len(self.live))
        return tuple(tuple(output[i:i+2]) for i in range(0, len(output), 2))


@dataclass(frozen=True)
class Plan:
    reply: tuple
    changes: tuple = ()
    owner: int | None = None

    @property
    def banks(self):
        return {bank for bank, _, _ in self.changes}


def tag_lookup(bank, tag):
    return next(((key, entry) for key, entry in bank.items() if entry[0] == tag), None)


def by_key(bank, key):
    entry = bank.get(key)
    return record(key, entry) if entry is not None else error(1)


def by_tag(bank, tag):
    pair = tag_lookup(bank, tag)
    return record(*pair) if pair is not None else error(1)


QUERY = {2, 3, 130, 131, 8, 9}
WRITES = {0, 1, 4, 5, 128, 129, 132, 133, 6, 7, 10, 11, 12, 13}


def single(state, bank, op, a, b, value):
    table = state[bank]
    if op == 2:
        return Plan(by_key(table, a), owner=bank)
    if op == 3:
        return Plan(by_tag(table, a), owner=bank)
    if op == 0:
        held = tag_lookup(table, b)
        if held and held[0] != a:
            return Plan(error(4))
        return Plan(record(a, (b, value)), ((bank, a, (b, value)),))
    left = table.get(a)
    if left is None:
        return Plan(error(1))
    if op == 1:
        return Plan(record(a, left), ((bank, a, None),))
    if op == 4:
        if left[1] + value > 255:
            return Plan(error(2))
        updated = left[0], left[1] + value
        return Plan(record(a, updated), ((bank, a, updated),))
    right = table.get(b)
    if right is None:
        return Plan(error(1))
    if a == b:
        return Plan(record(a, left))
    updated_a = (right[0], left[1])
    updated_b = (left[0], right[1])
    return Plan(record(a, updated_a), ((bank, a, updated_a), (bank, b, updated_b)))


def chosen_lookup(state, op, target, selector):
    visit = ((0,), (1,), (0, 1), (1, 0))[selector]
    read = by_key if op == 8 else by_tag
    for bank in visit:
        reply = read(state[bank], target)
        if reply[0] != 1:
            return Plan(reply, owner=bank)
    return Plan(error(1))


def transfer_record(state, op, a, b):
    origin = int(op in (7, 11))
    target = 1 - origin
    start, dest = state[origin], state[target]
    entry = start.get(a)
    if entry is None:
        return Plan(error(1))
    if b in dest or tag_lookup(dest, entry[0]):
        return Plan(error(4))
    changes = [(target, b, entry)]
    if op in (6, 7):
        changes.insert(0, (origin, a, None))
    return Plan(record(b, entry), tuple(changes))


def cross(state, op, a, b, value):
    if op in (8, 9):
        return chosen_lookup(state, op, a, b)
    if op in (6, 7, 10, 11):
        return transfer_record(state, op, a, b)
    left, right = state[0].get(a), state[1].get(b)
    if left is None or right is None:
        return Plan(error(1))
    if op == 13:
        if value > left[1] or right[1] + value > 255:
            return Plan(error(2))
        updated_left = (left[0], left[1] - value)
        updated_right = (right[0], right[1] + value)
        return Plan(record(b, updated_right), ((0, a, updated_left), (1, b, updated_right)))
    held_a, held_b = tag_lookup(state[0], right[0]), tag_lookup(state[1], left[0])
    if held_a and held_a[0] != a or held_b and held_b[0] != b:
        return Plan(error(4))
    return Plan(record(a, right), ((0, a, right), (1, b, left)))


def action(state, command):
    op, a, b, value = command
    if a >= 16:
        return Plan(error(2))
    if op <= 5 or 128 <= op <= 133:
        bank, kind = divmod(op, 128)
        if kind in (0, 5) and b >= 16:
            return Plan(error(2))
        return single(state, bank, kind, a, b, value)
    if not 6 <= op <= 13 or b >= (4 if op in (8, 9) else 16):
        return Plan(error(2))
    return cross(state, op, a, b, value)


def apply(state, changes):
    for bank, key, entry in changes:
        if entry is None:
            del state[bank][key]
        else:
            state[bank][key] = entry


def frame(mode, *ops, revision=0, options=0):
    if len(ops) > 3:
        raise ValueError("three slots per frame")
    return bytes([mode, len(ops), revision, options, *(x for entry in ops for x in entry), *([0] * (12-4*len(ops)))])


def operation(opcode, a=0, b=0, value=0):
    return opcode, a, b, value


def response(status, attempted, revision, writes, replies=()):
    payload = [component for reply in replies for component in reply]
    return bytes([status, attempted, revision, writes, *payload, *([0] * (12-len(payload)))])


def transact(heap, state, live, revision, encoded, defect=None, legacy=False):
    mode, count, compare, options = encoded[:4]
    if mode > 4 or count > 3 or options > 1 or mode == 0 and count != 1:
        return response(2, 0, revision, 0), revision
    if mode == 2 and compare != revision:
        return response(4, 0, revision, 0), revision
    if count == 0:
        return response(0, 0, revision, 0), revision
    commands = [encoded[i:i+4] for i in range(4, 4+4*count, 4)]
    if mode == 4 and any(cmd[0] not in QUERY for cmd in commands):
        return response(2, 0, revision, 0), revision
    if mode == 0:
        cmd = commands[0]
        plan = action(state, cmd)
        if not plan.banks:
            return response(plan.reply[0], 1, revision, 0, (plan.reply,)), revision
        staged_banks = (0, 1) if 6 <= cmd[0] <= 13 else tuple(sorted(plan.banks))
        prepared = heap.staged(len(staged_banks))
        if prepared is None:
            return response(3, 1, revision, 0, (error(3),)), revision
        apply(state, plan.changes)
        for bank, ids in zip(staged_banks, prepared, strict=True):
            if bank in plan.banks:
                heap.release(live[bank])
                live[bank] = ids
            else:
                heap.release(ids)
        revision = (revision + 1) % 256
        return response(0, 1, revision, 1, (plan.reply,)), revision

    prepared = None if mode == 4 else heap.staged(2)
    if mode != 4 and prepared is None:
        return response(3, 0, revision, 0), revision
    working = [bank.copy() for bank in state]
    replies, written = [], set()
    writes = final = 0
    copied = survived_miss = read_after_copy = False
    for cmd in commands:
        op = cmd[0]
        plan = action(working, cmd)
        replies.append(plan.reply)
        if plan.reply[0]:
            if options == 1 and plan.reply[0] == 1 and op in QUERY:
                survived_miss = True
                continue
            final = plan.reply[0]
            failed_op = op
            break
        if copied and op in QUERY and plan.owner == 1:
            read_after_copy = True
        copied |= op == 10
        apply(working, plan.changes)
        written.update(plan.banks)
        writes += bool(plan.banks)
    promote = written if final == 0 and mode in (1,2) else set()
    if defect == 1 and final and mode == 1 and survived_miss and failed_op in WRITES and 1 in written:
        promote = {1}
    if prepared is not None:
        for bank, ids in enumerate(prepared):
            if bank in promote:
                state[bank] = working[bank]
                if legacy or defect == 3 and mode == 1 and bank == 1 and read_after_copy:
                    heap.release(ids)
                else:
                    heap.release(live[bank])
                    live[bank] = ids
            else:
                heap.release(ids)
    committed = final == 0 and mode in (1,2) and bool(written)
    if committed or defect == 4 and final == 0 and mode == 3 and written == {0,1}:
        revision = (revision + 1) % 256
    return response(final,len(replies),revision,writes if committed else 0,replies), revision


def expected(commands, initial, fail=0, defect=None, legacy=False):
    heap = Heap(fail)
    n, cap = len(commands), len(initial)
    if n > 1024 or n % 16 or cap < n:
        return 2, initial, heap
    if n == 0:
        return 0, initial, heap
    acquired = heap.staged(2)
    if acquired is None:
        return 3, initial, heap
    live = list(acquired)
    state = [{}, {}]
    output = bytearray()
    revision = 0
    for pos in range(0, n, 16):
        result, revision = transact(heap, state, live, revision, commands[pos:pos+16], defect, legacy)
        output.extend(result)
    heap.release([owner for pair in live for owner in pair])
    assert not heap.live
    return 0, bytes(output)+initial[n:], heap


def trace_steps(trace):
    pending = set()
    steps = []
    for event in trace:
        kind,*args = event
        if kind == "free":
            assert args[0] not in pending and args[0] != 0
            pending.add(args[0])
        else:
            steps.append((tuple(sorted(pending)), tuple(event)))
            pending.clear()
    steps.append((tuple(sorted(pending)), ()))
    return steps


def frame_corpus():
    op = operation
    f = frame
    seed = f(1, op(0,1,2,10), op(128,2,7,250))
    read = f(4, op(2,1), op(130,2), op(9,7,3), options=1)
    tests = {
        "empty": b"",
        "short_frame": bytes([1,1,0]),
        "oversize": bytes(1040),
        "capacity": seed,
        "malformed_mode": f(5, op(0,1,2,3)),
        "malformed_count": bytes([1,4,0,0]) + bytes(12),
        "bad_direct_count": f(0, op(2,1), op(2,2)),
        "bad_option": f(1, op(2,1), options=2),
        "empty_valid": f(1)+f(3)+f(4),
        "stale_empty": seed + f(2, revision=0),
        "direct_all_primitives": b"".join(f(0, cmd) for cmd in (
            op(0,1,2,249),op(0,3,4,7),op(4,1,0,6),op(4,1,0,1),
            op(2,1),op(3,4),op(5,1,3),op(5,3,3),op(1,1),op(2,1),op(3,4),op(1,6))),
        "direct_cross_transfer": seed+f(0,op(6,1,4))+f(0,op(7,4,3))+read,
        "direct_cross_copy": seed+f(0,op(10,1,4))+f(0,op(11,2,3))+read,
        "direct_cross_preflight": seed+f(0,op(6,3,4))+f(0,op(10,1,2))+f(0,op(12,1,2))+f(0,op(13,1,2,5)),
        "bank_b_primitives": b"".join(f(0, cmd) for cmd in (
            op(128,1,1,250),op(128,3,3,7),op(132,1,0,5),op(132,1,0,1),
            op(130,1),op(131,3),op(133,1,3),op(133,3,3),op(129,1),op(130,1),op(131,3))),
        "staged_write_then_read": seed+f(1,op(6,1,4),op(9,2,2),op(130,4))+read,
        "no_working_publish": seed+f(1,op(2,1),op(130,2))+read,
        "compare_accept_stale": seed+f(2,op(4,1,0,5),revision=1)+f(2,op(129,2),revision=1)+read,
        "compare_accept_current": seed+f(2,op(4,1,0,5),revision=1)+f(2,op(129,2),revision=2)+read,
        "cross_tag_conflict": seed+f(1,op(128,3,2,1),op(6,1,4))+read,
        "double_index_exchange": seed+f(1,op(12,1,2),op(8,1,3),op(9,2,3))+read,
        "overflow_transfer_rollback": seed+f(1,op(128,9,9,9),op(13,1,2,6))+read,
        "successful_transfer": seed+f(1,op(13,1,2,5),op(2,1),op(130,2))+read,
        "read_only_preflight": seed+f(4,op(2,1),op(128,4,6,6),op(130,2))+read,
        "read_missing_fatal": seed+f(4,op(2,8),op(130,2))+read,
        "read_missing_tolerated": seed+f(4,op(2,8),op(130,2),options=1)+read,
        "unknown_opcode_rollback": seed+f(1,op(128,6,6,3),op(155,1))+read,
        "invalid_selector": seed+f(4,op(8,1,4))+read,
        "defect01_rollback_after_tolerated_read": seed+f(1,op(8,9,0),op(128,4,4,4),op(6,1,4),options=1)
            +f(4,op(130,4),op(2,1),op(131,4),options=1)+f(2,op(4,1,0,9),revision=1),
        "defect01_without_allowance": seed+f(1,op(8,9,0),op(128,4,4,4),op(6,1,4))
            +f(4,op(130,4),op(2,1),op(131,4),options=1),
        "defect03_identity_after_copy_and_query": seed+f(1,op(10,1,4),op(9,2,3))
            +f(1,op(129,4),op(131,7))+read,
        "defect03_same_copy_without_bank_b_query": seed+f(1,op(10,1,4),op(2,1))+read,
        "defect04_preview_then_compare": seed+f(3,op(0,3,5,5),op(128,4,6,6),op(8,4,3))
            +f(2,op(4,1,0,2),revision=1)+read,
        "defect04_preview_only_one_bank": seed+f(3,op(0,3,5,5),op(2,3))
            +f(2,op(4,1,0,2),revision=1)+read,
        "maximum_64_frames": f(1,op(0,1,2,5))+f(4,op(2,1))*63,
    }
    rng = Random(29004)
    opcodes = (*range(14), *range(128,134), 14, 255)
    for i in range(12):
        prefix = seed+f(1,op(0,4,9,55),op(128,3,8,11),op(128,7,2,1))
        sequence = [prefix]
        for _ in range(7):
            sequence.append(f(rng.randrange(5), *(op(rng.choice(opcodes),rng.randrange(6),
                             rng.randrange(6),rng.choice([0,1,4,15,250])) for _ in range(rng.randrange(1,4))),
                              revision=rng.randrange(6),options=rng.randrange(2)))
        tests[f"fixed_random_{i:02}"] = b"".join(sequence)+read
    return tests


def cases_with_oom():
    tests = frame_corpus()
    for name, commands in tests.items():
        cap = max(0,len(commands)-1) if name=="capacity" else min(1060,len(commands)+13)
        output = bytes([0xC3]) * cap
        attempts = expected(commands,output)[2].next_id
        if name.startswith("fixed_random_") or name=="maximum_64_frames":
            faults = sorted({pos for pos in (0,1,4,5,attempts//2,attempts) if 0<=pos<=attempts})
        else:
            faults = range(attempts+1)
        for point in faults:
            yield name, commands, output, point
