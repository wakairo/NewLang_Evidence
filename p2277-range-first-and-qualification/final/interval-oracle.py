import ctypes
import operator
from itertools import combinations_with_replacement, product
from pathlib import Path
import random

library = ctypes.CDLL(Path(__file__).resolve().with_suffix(".so"))
check = library.range_test
check.argtypes = [ctypes.c_uint] * 2 + [ctypes.c_uint64] * 4
check.restype = ctypes.c_bool
rng = random.Random(2277)
total = 0
for signed in (False, True):
    for width_index, width in enumerate((8, 16, 32, 64)):
        kind = 4 * signed + width_index
        low = -(1 << (width - 1)) if signed else 0
        high = (1 << (width - signed)) - 1
        boundary = sorted({low, low + 1, max(low, -2), max(low, -1), 0, 1, 2,
                           high // 2, high - 1, high})
        edges = list(combinations_with_replacement(boundary, 2))
        random_intervals = (
            tuple(sorted(rng.randint(low, high) for _ in range(2)))
            for _ in range(4000)
        )
        random_pairs = zip(random_intervals, random_intervals)
        checked = 0
        for first, second in (*product(edges, repeat=2), *random_pairs):
            for op_id, op in enumerate((operator.add, operator.sub, operator.mul)):
                corners = [op(a, b) for a, b in product(first, second)]
                expected = min(corners) >= low and max(corners) <= high
                actual = check(kind, op_id, *(value - low for value in first + second))
                assert actual == expected, (width, signed, op, first, second, expected)
                checked += 1
        print(f"{'i' if signed else 'u'}{width} {checked}")
        total += checked
print("PASS", total)
