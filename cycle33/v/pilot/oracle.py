"""Independent functional oracle for the paired pilot.

A case starts with an empty ledger and storage. Its input uses one header word
and one six-word tuple per operation. Expected output is independent of the
candidate's implementation and of the observer's storage format.
"""

from dataclasses import dataclass, field
from enum import IntEnum
from random import Random

U32_LIMIT = 1 << 32
U64_MAX = (1 << 64) - 1


class Op(IntEnum):
    SNAPSHOT = 1
    QUERY = 2
    STATE = 3
    INTERVAL = 4
    DISPOSE = 5
    BEGIN = 6
    ADD = 7
    COMMIT = 8
    RECEIPT = 9
    RECOVER = 10
    RETIRE = 11
    FAULT = 12
    SIZE = 13
    REOPEN = 14
    SNAPSHOT_BATCH = 16
    SEED_SERIAL = 17


class Kind(IntEnum):
    OK = 0
    NO_GENERATION = 1
    ABSENT = 2
    FOUND = 3
    RANGE = 4
    INVALID = 5
    ID_CONFLICT = 6
    OOM = 7
    WRITE_INTERRUPTED = 8
    ACK_LOST = 9
    READ_INTERRUPTED = 10
    REPLAY = 11


@dataclass
class Case:
    needs: tuple = ()
    commands: list = field(default_factory=list)
    expected: list = field(default_factory=list)
    alloc: list = field(default_factory=list)
    storage: list = field(default_factory=list)

    def step(self, op, args=(), result=(Kind.OK, 0, 0, 0)):
        if len(args) > 5 or len(result) != 4:
            raise ValueError("wrong operation or result shape")
        self.commands.append([int(op), *args, *([0] * (5 - len(args)))])
        self.expected.append([int(result[0]), *result[1:]])
        return len(self.commands) - 1

    def snapshot(self, start, end, value, generation, status=Kind.OK):
        return self.step(
            Op.SNAPSHOT,
            (start, end, value),
            self.completion(status, generation, int(start != end)),
        )

    def start_batch(self, operations):
        self.step(Op.BEGIN)
        for operation in operations:
            self.step(Op.ADD, operation)

    def batch(self, operations, generation, count, status=Kind.OK):
        self.start_batch(operations)
        return self.step(Op.COMMIT, result=self.completion(status, generation, count))

    def state(self, generation, count=0, selector=0):
        result = (Kind.OK, generation, count, 0) if generation else (Kind.NO_GENERATION, 0, 0, 0)
        return self.step(Op.STATE, (selector,), result)

    def query(self, selector, generation, key, value=None):
        if not generation:
            result = (Kind.NO_GENERATION, 0, 0, 0)
        elif value is None:
            result = (Kind.ABSENT, generation, 0, 0)
        else:
            result = (Kind.FOUND, generation, value, 0)
        return self.step(Op.QUERY, (selector, key), result)

    def contents(self, generation, intervals, selector=0):
        self.state(generation, len(intervals), selector)
        for index, (lo, hi, value) in enumerate(intervals):
            self.step(Op.INTERVAL, (selector, index), (Kind.OK, lo, hi, value))

    def receipt(self, operation_id, generation=None):
        result = (Kind.REPLAY, generation, 0, 0) if generation else (Kind.ABSENT, 0, 0, 0)
        return self.step(Op.RECEIPT, (operation_id,), result)

    def recover(self, generation, count, status=Kind.OK, cold=False):
        op = Op.REOPEN if cold else Op.RECOVER
        return self.step(op, result=self.completion(status, generation, count))

    @staticmethod
    def completion(status, generation, count):
        if status in (Kind.OK, Kind.REPLAY):
            return (status, generation, count, 0)
        return (status, 0, 0, 0)

    def render(self, name, data):
        # Releases after the last result belong to the last operation, and so does the
        # clean-up before pilot_main returns. A rule about the last operation therefore
        # needs one more operation behind it. This one changes nothing.
        if any(rule.get("op") == len(self.commands) - 1 for rule in self.alloc):
            self.step(Op.FAULT, (0, 0, 0))
        words = [len(self.commands)]
        rows = []
        coordinate_words = {Op.SNAPSHOT: (1, 2), Op.QUERY: (2,), Op.ADD: (2, 3)}
        for command, expected in zip(self.commands, self.expected, strict=True):
            mapped_command = command.copy()
            mapped_result = expected.copy()
            for index in coordinate_words.get(command[0], ()):
                mapped_command[index] = data.coordinate(command[index])
            if command[0] == Op.INTERVAL and expected[0] == Kind.OK:
                mapped_result[1] = data.coordinate(expected[1])
                mapped_result[2] = data.coordinate(expected[2])
            words.extend(mapped_command)
            rows.append(mapped_result)
        if not self.commands or any(not 0 <= word <= U64_MAX for word in words):
            raise ValueError(f"invalid operation stream for {name}")
        if any(not 0 <= value <= U64_MAX for row in rows for value in row):
            raise ValueError(f"invalid expected output for {name}")
        spec = {
            "id": name,
            "needs": list(self.needs),
            "words": words,
            "expect": rows,
            "alloc": [*self.alloc, {"action": "live", "min": 0, "max": 0}],
        }
        if self.storage:
            spec["storage"] = self.storage
        return spec


@dataclass(frozen=True)
class Data:
    base: int
    first: int
    second: int
    third: int
    operation: int
    stride: int

    @classmethod
    def for_seed(cls, seed):
        rng = Random(seed)
        base = rng.randrange(2048, U32_LIMIT - 2048)
        first, second, third = rng.sample(range(1, 1 << 24), 3)
        operation = rng.randrange(100, 1 << 48)
        stride = 1 if seed == 0 else rng.randrange(2, 13)
        return cls(base, first, second, third, operation, stride)

    def coordinate(self, value):
        offset = value - self.base
        if -20 <= offset <= 30:
            return self.base + offset * self.stride
        return value

    def item(self, offset, start, end, value):
        return (self.operation + offset, self.base + start, self.base + end, value)


class Fault(IntEnum):
    CLEAR = 0
    ALLOC = 1
    WRITE = 2
    MARKER = 3
    ACK = 4
    READ = 5
    TRUNCATE = 6


KEY = 1
VALUE = 2
RECEIPT = 3
BOTH_TABLES = 0


def fault(case, mode, target=0, occurrence=1):
    if mode == Fault.CLEAR:
        occurrence = 0
    return case.step(Op.FAULT, (int(mode), target, occurrence))


def alloc_event(case, op, action, **constraints):
    if constraints.get("max") == 0:
        constraints.setdefault("min", 0)
    case.alloc.append({"op": op, "action": action, **constraints})


def storage_event(case, op, action, **constraints):
    if constraints.get("max") == 0:
        constraints.setdefault("min", 0)
    case.storage.append({"op": op, "action": action, **constraints})


def snapshots(case, data, entries, generation):
    case.start_batch(
        [(0, data.base + start, data.base + end, value) for start, end, value in entries]
    )
    return case.step(
        Op.SNAPSHOT_BATCH,
        result=case.completion(Kind.OK, generation, len(entries)),
    )


def f1(cases, data):
    base, first, second = data.base, data.first, data.second

    case = Case()
    case.state(0)
    case.query(0, 0, base)
    cases["1a.1"] = case

    case = Case(("1a.1",))
    op = case.snapshot(base, base, first, 1)
    alloc_event(case, op, "alloc", roles=[KEY, VALUE], max=0)
    case.state(1)
    cases["1a.2"] = case

    case = Case(("1a.2",))
    case.query(1, 0, base)
    case.snapshot(base, base, first, 1)
    case.query(1, 1, base)
    cases["1a.3"] = case

    case = Case()
    case.snapshot(base, base + 9, first, 1)
    case.query(0, 1, base + 5, first)
    cases["1a.4"] = case

    case = Case(("1a.4",))
    case.snapshot(base, base + 9, first, 1)
    case.query(1, 1, base - 1)
    case.query(0, 1, base + 9)
    cases["1a.5"] = case

    case = Case(("1a.4",))
    op = snapshots(case, data, [(0, 2, first), (4, 5, second)], 1)
    case.contents(1, [(base, base + 2, first), (base + 4, base + 5, second)])
    alloc_event(case, op, "alloc", role=KEY, success=True, min=1)
    cases["1b.1"] = case

    case = Case(("1a.4",))
    op = snapshots(
        case, data, [(0, 1, first), (2, 3, second), (4, 7, data.third)], 1
    )
    case.state(1, 3)
    case.query(1, 1, base + 6, data.third)
    alloc_event(case, op, "alloc", role=VALUE, success=True, min=1)
    cases["1b.2"] = case

    case = Case(("1b.1", "1b.2"))
    snapshots(case, data, [(0, 3, second), (3, 4, first), (7, 9, data.third)], 1)
    case.query(0, 1, base + 2, second)
    case.query(0, 1, base + 3, first)
    case.query(0, 1, base + 8, data.third)
    cases["1b.3"] = case

    case = Case(("1a.4",))
    op = case.snapshot(base, base + 4, first, 1)
    alloc_event(case, op, "alloc", role=KEY, success=True, min=1)
    alloc_event(case, op, "alloc", role=VALUE, success=True, min=1)
    cases["1b.4"] = case

    case = Case(("1a.4",))
    case.snapshot(base, base + 4, first, 1)
    case.snapshot(base + 7, base + 9, second, 2)
    case.state(2, 1)
    cases["1b.5"] = case

    for ordinal in (1, 2):
        case = Case(("1b.4",))
        fault(case, Fault.ALLOC, BOTH_TABLES, ordinal)
        op = case.snapshot(base, base + 3, first, 0, Kind.OOM)
        case.state(0)
        if ordinal == 1:
            alloc_event(case, op, "alloc", roles=[KEY, VALUE], success=True, max=0)
        else:
            alloc_event(case, op, "alloc", roles=[KEY, VALUE], success=True, min=1)
        alloc_event(case, op, "alloc", roles=[KEY, VALUE], success=False, fault=True, min=1)
        cases[f"1c.{ordinal}"] = case

    for suffix in (3, 4, 5):
        case = Case(("1a.4", "1c.2"))
        case.snapshot(base, base + 3, first, 1)
        fault(case, Fault.ALLOC, BOTH_TABLES, 2)
        op = case.snapshot(base, base + 8, second, 0, Kind.OOM)
        if suffix == 3:
            case.state(1, 1)
        elif suffix == 4:
            case.query(0, 1, base + 2, first)
            case.query(0, 1, base + 7)
        else:
            alloc_event(case, op, "free", roles=[KEY, VALUE], new=True, min=1)
            alloc_event(case, op, "free", roles=[KEY, VALUE], new=False, max=0)
        cases[f"1c.{suffix}"] = case

    for suffix in range(1, 6):
        case = Case(("1a.4",))
        if suffix != 2:
            case.snapshot(base, base + 3, first, 1)
        op = case.step(Op.DISPOSE)
        if suffix == 1:
            alloc_event(case, op, "free", role=KEY, min=1)
            alloc_event(case, op, "free", role=VALUE, min=1)
        elif suffix == 2:
            case.step(Op.DISPOSE)
            case.state(0)
        elif suffix == 3:
            case.query(0, 0, base)
        elif suffix == 4:
            case.snapshot(base + 2, base + 4, second, 2)
            case.query(0, 2, base + 2, second)
        else:
            case.snapshot(base, base + 6, first, 2)
            case.state(2, 1)
        cases[f"1d.{suffix}"] = case


def f2(cases, data):
    base, first, second, third = data.base, data.first, data.second, data.third

    def shifted(rows):
        return [(base + start, base + end, value) for start, end, value in rows]

    overlaps = [
        ((0, 3), [(0, 3, second), (3, 8, first)]),
        ((5, 10), [(1, 5, first), (5, 10, second)]),
        ((0, 10), [(0, 10, second)]),
        ((3, 5), [(1, 3, first), (3, 5, second), (5, 8, first)]),
        ((10, 12), [(1, 8, first), (10, 12, second)]),
    ]
    for index, ((lo, hi), expected) in enumerate(overlaps, start=1):
        case = Case(("1a.4",))
        case.snapshot(base + 1, base + 8, first, 1)
        case.batch([data.item(0, lo, hi, second)], 2, len(expected))
        case.contents(2, shifted(expected))
        cases[f"2a.{index}"] = case

    normalizations = [
        ([(0, 2, first), (2, 4, first)], [(0, 4, first)]),
        ([(0, 2, first), (2, 4, second)], [(0, 2, first), (2, 4, second)]),
        ([(0, 2, first), (3, 5, first)], [(0, 2, first), (3, 5, first)]),
        ([(0, 2, first), (4, 6, first), (2, 4, first)], [(0, 6, first)]),
        ([(7, 8, third), (0, 1, first), (4, 5, second)], [(0, 1, first), (4, 5, second), (7, 8, third)]),
    ]
    for index, (updates, expected) in enumerate(normalizations, start=1):
        case = Case(("1b.3", "2a.5"))
        case.batch([data.item(n, lo, hi, value) for n, (lo, hi, value) in enumerate(updates)], 1, len(expected))
        case.contents(1, shifted(expected))
        cases[f"2b.{index}"] = case

    batches = [
        ([(0, 7, first), (2, 4, second), (3, 6, third)], [(0, 2, first), (2, 3, second), (3, 6, third), (6, 7, first)]),
        ([(2, 8, first), (0, 4, second)], [(0, 4, second), (4, 8, first)]),
        ([(0, 2, first), (7, 9, second)], [(0, 2, first), (7, 9, second)]),
        ([(0, 2, first), (7, 9, second), (2, 7, first)], [(0, 7, first), (7, 9, second)]),
    ]
    for index, (updates, expected) in enumerate(batches, start=1):
        case = Case(("1a.4", "2a.4"))
        case.start_batch([data.item(n, lo, hi, value) for n, (lo, hi, value) in enumerate(updates)])
        if index == 4:
            case.state(0)
        case.step(Op.COMMIT, result=case.completion(Kind.OK, 1, len(expected)))
        case.contents(1, shifted(expected))
        cases[f"2c.{index}"] = case

    case = Case(("1c.4", "2a.4"))
    case.snapshot(base, base + 4, first, 1)
    case.batch([data.item(0, 0, 2, second), data.item(1, 4, 3, third)], 0, 0, Kind.INVALID)
    case.contents(1, shifted([(0, 4, first)]))
    cases["2c.5"] = case

    case = Case(("1a.4", "2a.4"))
    case.snapshot(base, base + 5, first, 1)
    case.batch([data.item(0, 3, 3, second)], 2, 1)
    case.contents(2, shifted([(0, 5, first)]))
    case.receipt(data.operation, 2)
    cases["2d.1"] = case

    case = Case(("2a.4",))
    case.batch([data.item(0, 7, 1, second)], 0, 0, Kind.INVALID)
    case.state(0)
    cases["2d.2"] = case

    case = Case(("2a.4",))
    case.batch([(data.operation, U32_LIMIT - 1, U32_LIMIT, first)], 1, 1)
    case.query(0, 1, U32_LIMIT - 1, first)
    case.contents(1, [(U32_LIMIT - 1, U32_LIMIT, first)])
    cases["2d.3"] = case

    case = Case(("2a.4",))
    case.batch([(data.operation, U32_LIMIT - 1, U32_LIMIT + 1, first)], 0, 0, Kind.RANGE)
    case.state(0)
    cases["2d.4"] = case

    case = Case()
    op = case.step(Op.SIZE, (U64_MAX, 0), (Kind.RANGE, 0, 0, 0))
    alloc_event(case, op, "alloc", max=0)
    case.state(0)
    cases["2d.5"] = case


def f3(cases, data):
    base, first, second = data.base, data.first, data.second
    row = data.item(0, 0, 6, first)
    conflict = data.item(0, 0, 6, second)
    other = data.item(1, 2, 4, second)

    def initial(needs):
        case = Case(needs)
        case.batch([row], 1, 1)
        return case

    case = Case(("2a.4", "2c.4"))
    case.batch([row, row], 1, 1)
    case.receipt(row[0], 1)
    cases["3a.1"] = case

    case = Case(("3a.1", "2c.2"))
    case.batch([row, other, row], 1, 3)
    case.query(0, 1, base + 2, second)
    case.query(0, 1, base + 1, first)
    cases["3a.2"] = case

    case = initial(("3a.1",))
    case.batch([], 1, 1)
    case.batch([row], 1, 1, Kind.REPLAY)
    case.state(1, 1)
    cases["3a.3"] = case

    case = initial(("3a.3",))
    case.batch([other], 2, 3)
    case.batch([row, other], 2, 3, Kind.REPLAY)
    case.receipt(row[0], 1)
    case.receipt(other[0], 2)
    cases["3a.4"] = case

    case = initial(("3a.2", "3a.3"))
    case.batch([row, other, other], 2, 3)
    case.state(2, 3)
    case.query(0, 2, base + 2, second)
    cases["3a.5"] = case

    case = Case(("3a.1",))
    case.batch([row, conflict], 0, 0, Kind.ID_CONFLICT)
    case.state(0)
    case.receipt(row[0])
    cases["3b.1"] = case

    case = initial(("3b.1",))
    case.batch([conflict], 0, 0, Kind.ID_CONFLICT)
    case.contents(1, [(base, base + 6, first)])
    cases["3b.2"] = case

    case = initial(("2d.2", "2d.4", "3b.2"))
    case.batch([conflict, data.item(1, 6, 5, second)], 0, 0, Kind.INVALID)
    case.batch([conflict, (other[0], U32_LIMIT, U32_LIMIT + 1, first)], 0, 0, Kind.RANGE)
    case.state(1, 1)
    cases["3b.3"] = case

    case = initial(("3b.2",))
    case.batch([other], 2, 3)
    case.batch([conflict], 0, 0, Kind.ID_CONFLICT)
    case.receipt(row[0], 1)
    case.receipt(other[0], 2)
    case.query(0, 2, base + 3, second)
    cases["3b.4"] = case

    case = initial(("3b.2", "2c.5"))
    case.batch([other, conflict], 0, 0, Kind.ID_CONFLICT)
    case.receipt(other[0])
    case.query(0, 1, base + 3, first)
    cases["3b.5"] = case

    for suffix in (1, 2, 3, 4):
        case = initial(("3a.4", "3b.2"))
        case.batch([other], 2, 3)
        case.batch([data.item(2, 3, 5, first)], 3, 3)
        if suffix == 4:
            case.batch([conflict], 0, 0, Kind.ID_CONFLICT)
        else:
            case.batch([row], 3, 3, Kind.REPLAY)
            case.receipt(row[0], 1)
        if suffix in (1, 3):
            case.query(1, 0, base + 2)
        if suffix in (3, 4):
            case.query(0, 3, base + 3, first)
        cases[f"3c.{suffix}"] = case

    for suffix in (5, 7, 8):
        case = initial(("3b.4", "1c.4"))
        case.start_batch([other, data.item(2, 7, 8, second)])
        fault(case, Fault.ALLOC, RECEIPT)
        op = case.step(Op.COMMIT, result=case.completion(Kind.OOM, 0, 0))
        alloc_event(case, op, "alloc", role=RECEIPT, success=False, fault=True, min=1)
        case.state(1, 1)
        if suffix == 7:
            case.receipt(other[0])
            case.receipt(data.operation + 2)
        if suffix == 8:
            case.receipt(row[0], 1)
            case.batch([row], 1, 1, Kind.REPLAY)
            case.query(0, 1, base + 3, first)
        cases[f"3c.{suffix}"] = case

    case = Case()
    op = case.step(Op.SIZE, (0, U64_MAX), (Kind.RANGE, 0, 0, 0))
    alloc_event(case, op, "alloc", max=0)
    case.state(0)
    cases["3c.6"] = case

    case = Case(("3a.3",))
    boundary = (U64_MAX, base, base + 2, first)
    case.step(Op.SEED_SERIAL, (U64_MAX - 1,))
    case.batch([boundary], U64_MAX, 1)
    case.batch([boundary], U64_MAX, 1, Kind.REPLAY)
    case.receipt(U64_MAX, U64_MAX)
    case.batch([other], 0, 0, Kind.RANGE)
    conflicting_boundary = (U64_MAX, base, base + 2, second)
    case.batch([conflicting_boundary], 0, 0, Kind.ID_CONFLICT)
    case.batch([conflicting_boundary, other], 0, 0, Kind.RANGE)
    case.state(U64_MAX, 1)
    cases["3c.9"] = case

    case = initial(("3a.4", "1d.1"))
    case.step(Op.DISPOSE)
    case.receipt(row[0], 1)
    case.batch([row], 0, 0, Kind.REPLAY)
    case.state(0)
    cases["3c.10"] = case


def f4(cases, data):
    base, first, second, third = data.base, data.first, data.second, data.third
    original = data.item(0, 0, 9, first)
    update = data.item(1, 3, 6, second)
    later = data.item(2, 10, 11, third)

    def start(needs):
        case = Case(needs)
        case.batch([original], 1, 1)
        return case

    def break_publish(case, mode=Fault.MARKER, occurrence=1):
        case.start_batch([update])
        fault(case, mode, occurrence=occurrence)
        status = Kind.ACK_LOST if mode == Fault.ACK else Kind.WRITE_INTERRUPTED
        op = case.step(Op.COMMIT, result=case.completion(status, 0, 0))
        return op

    def assert_original(case):
        case.contents(1, [(base, base + 9, first)])
        case.receipt(original[0], 1)
        case.receipt(update[0])

    for suffix, mode, ordinal in (
        (1, Fault.WRITE, 1),
        (2, Fault.WRITE, 2),
        (3, Fault.MARKER, 1),
        (4, Fault.MARKER, 1),
        (5, Fault.WRITE, 2),
    ):
        case = start(("2a.4", "3a.1"))
        op = break_publish(case, mode, ordinal)
        if mode == Fault.WRITE:
            storage_event(case, op, "write", result=0, fault=True, min=1)
            storage_event(case, op, "write", result=1, min=ordinal - 1, max=ordinal - 1)
        else:
            storage_event(case, op, "write", result=1, min=1)
            storage_event(case, op, "commit", result=0, fault=True, min=1)
        if suffix == 5:
            case.recover(1, 1, cold=True)
            op = case.batch([later], 2, 2)
            storage_event(case, op, "write", result=1, min=1)
            storage_event(case, op, "commit", result=1, min=1)
            case.recover(2, 2, cold=True)
            case.query(0, 2, base + 10, third)
            case.receipt(update[0])
        else:
            case.recover(1, 1, cold=True)
            assert_original(case)
            if suffix == 4:
                case.query(0, 1, base + 7, first)
                case.query(0, 1, base + 10)
        cases[f"4a.{suffix}"] = case

    for suffix in range(1, 6):
        case = start(("2a.4", "3a.1"))
        op = case.batch([update], 2, 3)
        storage_event(case, op, "commit", result=1, min=1)
        if suffix in (2, 3):
            op = case.batch([later], 3, 4)
            storage_event(case, op, "commit", result=1, min=1)
            case.recover(3, 4, cold=True)
            if suffix == 2:
                case.receipt(update[0], 2)
                case.receipt(later[0], 3)
            else:
                case.query(0, 3, base + 4, second)
                case.query(0, 3, base + 10, third)
        elif suffix == 4:
            case.recover(2, 3, cold=True)
            case.state(2, 3)
        elif suffix == 5:
            case.recover(2, 3, cold=True)
            case.contents(2, [(base, base + 3, first), (base + 3, base + 6, second), (base + 6, base + 9, first)])
        else:
            case.query(0, 2, base + 4, second)
        cases[f"4b.{suffix}"] = case

    for suffix in range(1, 6):
        case = start(("4b.4",))
        case.batch([update], 2, 3)
        if suffix == 3:
            fault(case, Fault.ALLOC, BOTH_TABLES, 2)
            op = case.recover(0, 0, Kind.OOM, cold=True)
            alloc_event(case, op, "alloc", roles=[KEY, VALUE], success=False, fault=True, min=1)
            alloc_event(case, op, "free", roles=[KEY, VALUE], new=True, min=1)
            case.state(0)
        elif suffix != 5:
            fault(case, Fault.READ, occurrence=2)
            op = case.recover(0, 0, Kind.READ_INTERRUPTED)
            storage_event(case, op, "read", result=U64_MAX, fault=True, min=1)
        else:
            op = case.recover(2, 3)
        if suffix in (1, 2):
            case.query(0, 2, base + 4, second)
        if suffix in (2, 3, 5):
            for action in ("write", "commit", "truncate"):
                storage_event(case, op, action, max=0)
        if suffix in (2, 3, 4, 5):
            case.recover(2, 3, cold=True)
            case.query(0, 2, base + 4, second)
            case.receipt(update[0], 2)
        if suffix == 5:
            case.recover(2, 3)
            case.state(2, 3)
        cases[f"4c.{suffix}"] = case

    for suffix in range(1, 11):
        case = start(("3a.3", "4b.4"))
        if suffix == 1:
            break_publish(case)
            case.recover(1, 1, cold=True)
            case.receipt(update[0])
            case.batch([update], 2, 3)
            case.receipt(update[0], 2)
            cases["4d.1"] = case
            continue
        op = break_publish(case, Fault.ACK)
        storage_event(case, op, "commit", result=2, fault=True, min=1)
        if suffix == 2:
            case.state(2, 3)
            cases["4d.2"] = case
            continue
        case.recover(2, 3, cold=True)
        if suffix == 3:
            case.receipt(update[0], 2)
            case.batch([update], 2, 3, Kind.REPLAY)
        elif suffix == 4:
            case.batch([later], 3, 4)
            case.batch([update], 3, 4, Kind.REPLAY)
        elif suffix == 5:
            replay = case.batch([update, update], 2, 3, Kind.REPLAY)
            storage_event(case, replay, "write", max=0)
            storage_event(case, replay, "commit", max=0)
        elif suffix == 8:
            case.batch([later], 3, 4)
            case.batch([original], 3, 4, Kind.REPLAY)
            case.query(1, 0, base + 4)
        elif suffix == 9:
            modified = (update[0], update[1], update[2], third)
            case.batch([modified], 0, 0, Kind.ID_CONFLICT)
        else:
            case.batch([update], 2, 3, Kind.REPLAY)
        if suffix in (3, 4, 9):
            case.receipt(update[0], 2)
        if suffix in (5, 7, 9):
            case.contents(2, [(base, base + 3, first), (base + 3, base + 6, second), (base + 6, base + 9, first)])
        if suffix == 6:
            case.state(2, 3)
        if suffix == 10:
            case.batch([later], 3, 4)
            case.query(0, 3, base + 10, third)
        cases[f"4d.{suffix}"] = case


def f5(cases, data):
    base, first, second, third = data.base, data.first, data.second, data.third

    def initial(needs):
        case = Case(needs)
        case.snapshot(base, base + 8, first, 1)
        snapshots(case, data, [(1, 4, second), (5, 7, third)], 2)
        return case

    for suffix in range(1, 6):
        case = initial(("1b.3", "1b.5"))
        if suffix == 1:
            case.state(1, 1, selector=1)
            case.state(2, 2)
        elif suffix == 2:
            case.contents(1, [(base, base + 8, first)], selector=1)
            case.state(2, 2)
        elif suffix == 3:
            case.query(1, 1, base + 2, first)
            case.query(1, 1, base + 6, first)
        elif suffix == 4:
            case.query(1, 1, base + 2, first)
            case.query(2, 2, base + 2, second)
        else:
            fault(case, Fault.ALLOC, BOTH_TABLES, 2)
            case.snapshot(base, base + 6, second, 0, Kind.OOM)
            case.query(1, 1, base + 2, first)
            case.query(2, 2, base + 2, second)
        cases[f"5a.{suffix}"] = case

    for suffix in range(1, 8):
        case = initial(("5a.1", "5a.4"))
        if suffix in (1, 3, 4):
            case.step(Op.RETIRE, (1,))
        if suffix == 1:
            case.state(0, selector=1)
        elif suffix == 2:
            case.step(Op.RETIRE, (2,), (Kind.INVALID, 0, 0, 0))
            case.state(1, 1, selector=1)
        elif suffix == 3:
            case.query(1, 0, base + 5)
        elif suffix == 4:
            case.query(0, 2, base + 2, second)
        elif suffix == 5:
            case.snapshot(base + 5, base + 8, third, 3)
            case.query(1, 0, base + 2)
            case.query(2, 2, base + 2, second)
        elif suffix == 6:
            fault(case, Fault.ALLOC, BOTH_TABLES, 2)
            case.snapshot(base + 5, base + 8, third, 0, Kind.OOM)
            case.query(1, 1, base + 2, first)
        else:
            op = case.snapshot(base + 5, base + 8, third, 3)
            alloc_event(case, op, "free", role=KEY, new=False, min=1)
            alloc_event(case, op, "free", role=VALUE, new=False, min=1)
            case.query(0, 3, base + 6, third)
            case.query(2, 2, base + 2, second)
            case.query(1, 0, base + 2)
        cases[f"5b.{suffix}"] = case

    original = data.item(0, 0, 7, first)
    update = data.item(1, 2, 4, second)
    for suffix in (8, 9, 10):
        case = Case(("4b.4", "5a.4"))
        case.batch([original], 1, 1)
        case.batch([update], 2, 3)
        if suffix != 9:
            case.step(Op.RETIRE, (1,))
        if suffix == 8:
            case.receipt(original[0], 1)
            case.batch([original], 2, 3, Kind.REPLAY)
            case.query(1, 0, base + 3)
        else:
            case.recover(2, 3, cold=True)
            case.query(1, 1 if suffix == 9 else 0, base + 3, first if suffix == 9 else None)
            case.query(2, 2, base + 3, second)
        cases[f"5b.{suffix}"] = case


def suite(phase: int, seed: int) -> list[dict]:
    """Return the frozen diagnostics for phase 1 (85) or phase 2 (100).

    The public suite uses seed zero. The same scenario templates with sealed
    positive seeds select independently varied concrete values; no sealed
    seeds are stored here.
    """
    if type(phase) is not int or phase not in (1, 2):
        raise ValueError("phase must be 1 or 2")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    cases = {}
    data = Data.for_seed(seed)
    f1(cases, data)
    f2(cases, data)
    f3(cases, data)
    f4(cases, data)
    if phase == 2:
        f5(cases, data)
    expected_count = 85 if phase == 1 else 100
    if len(cases) != expected_count:
        raise ValueError(f"phase {phase} catalogue must have {expected_count} checks")
    previous = set()
    result = []
    for name, case in cases.items():
        if not previous.issuperset(case.needs):
            raise ValueError(f"unknown or forward prerequisites for {name}: {case.needs}")
        result.append(case.render(name, data))
        previous.add(name)
    return result
