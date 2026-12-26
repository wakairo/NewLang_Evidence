"""Runs the three programs whose refusal turns into an acceptance under smaller limits, on every small input.
Every sum, difference and access is asserted. The functions follow wider1.nl to wider3.nl by hand."""
import itertools


def sub(a, b):
    assert a >= b, (a, b)
    return a - b


def add(a, b, top=255):
    assert a + b <= top, (a, b)
    return a + b


arms = set()


def wider1(s, t, n, c, top):
    def k():
        if not c:
            return 0, False
        if not n <= s:
            return 0, True
        i = 0
        while True:
            if not n < s:
                return 0, True
            y = sub(s, n) if c else sub(s, i)
            if c:
                if n < s:
                    return s, False
                arms.add("wider1")
                i = add(i, 1, top)
            else:
                return y, False
    value, done = k()
    if done:
        return
    if n < s:
        assert n < s
    if value <= s:
        assert 0 + sub(s, value) <= s


def wider2(x, y):
    if not (y < x and x < 3):
        return
    i, m, o = 0, x, x
    while True:
        if i < 3:
            if y >= x:
                arms.add("wider2")
                sub(o, x)
            if o == 8:
                k = x
                break
            sub(8, m)
            i, m = add(i, 1), y
        else:
            k = m
            break
    h = 1
    if y != k:
        i, m, o = 0, k, k
        while True:
            if not i < 3:
                h = o
                break
            if y != o:
                if k <= m:
                    sub(8, k)
                if o == 3:
                    h = y
                    break
                i, m = add(i, 1), k
            else:
                add(m, o)
                if k != m:
                    i, m = add(i, 1), o
                else:
                    sub(o, m)
                    h = o
                    break
    if y <= 8:
        sub(8, k)
    sub(8, k)
    if k >= h:
        add(y, h)


def wider3(x, y):
    if not (x == y and x <= 8):
        return
    k = y
    if y == 0:
        i, m, o = 0, y, x
        while True:
            if not i < 3:
                k = x
                break
            if m != 0:
                sub(m, o)
            if m < x:
                arms.add("wider3")
                sub(3, o)
                i, m, o = add(i, 1), 1, m
            elif y == m:
                sub(m, y)
                i, o = add(i, 1), m
            else:
                k = m
                break
    i, m, o = 0, x, k
    while True:
        if not i < 3:
            h = m
            break
        if k < m:
            h = 1
            break
        i = add(i, 1)
    if h <= y:
        sub(k, k)
    if h < 8:
        sub(k, h)


for s, t, n, c in itertools.product(range(12), range(2), range(14), (False, True)):
    wider1(s, t, n, c, 2**64 - 1)
for x, y in itertools.product(range(256), repeat=2):
    wider2(x, y)
    wider3(x, y)
print("every step stays in range; the arms that were entered:", sorted(arms) or "none")
