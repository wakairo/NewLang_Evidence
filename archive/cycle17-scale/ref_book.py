#!/usr/bin/env python3
"""ref_book.py: what book.nl must answer, written from the comment at its top and not from its code."""
import re
import zlib
import datetime
import base64
M = 2 ** 64


class Err(Exception): pass


class Book:
    def __init__(s, text):
        s.t, s.o, s.A, s.names, s.changes, s.day = text, bytearray(), [], {}, [], 0

    # lexemes: (kind, start, end, value)
    def scan(s, i):
        t = s.t
        while i < len(t) and t[i:i + 1] in b' \t\r': i += 1
        if i >= len(t) or t[i:i + 1] in (b'\n', b'#'): return 'end', i, i, 0
        m = re.compile(rb'[A-Za-z_][A-Za-z_0-9]*').match(t, i)
        if m: return 'name', i, m.end(), 0
        m = re.compile(rb'(\d+)(?:\.(\d{0,2}))?').match(t, i)
        if m:
            v = int(m[1]) * 100 + int((m[2] or b'').ljust(2, b'0'))
            return ('big' if v >= M or int(m[1]) >= M else 'number'), i, m.end(), v
        if t[i:i + 1] == b'"':
            m = re.compile(rb'(?:\\[^\n]|[^"\\\n]|\\(?=\n|\Z))*').match(t, i + 1)
            return 'text', i + 1, m.end(), 0
        return 'sign', i, i + 1, chr(t[i])

    def account(s, i):
        k, a, b, _ = s.scan(i)
        if k != 'name' or s.t[a:b] not in s.names: raise Err(2)
        return s.names[s.t[a:b]], b

    def amount(s, i):  # by recursion, where the program has two stacks
        def fits(v):
            if v >= M: raise Err(5)
            return v

        def atom(i):
            k, a, b, v = s.scan(i)
            if k == 'sign' and v == '(':
                x, i = sums(b)
                k, a, b, v = s.scan(i)
                if k != 'sign' or v != ')': raise Err(7)
                return x, b
            if k == 'number': return v, b
            if k == 'big': raise Err(5)
            if k != 'name': raise Err(7)
            return s.A[s.account(i)[0]]['money'], b

        def products(i):
            x, i = atom(i)
            while True:
                k, a, b, v = s.scan(i)
                if k != 'sign' or v not in '*/': return x, i
                y, i = atom(b)
                if v == '*': x = fits(x * y) // 100
                else:
                    if not y: raise Err(8)
                    x = fits(x * 100) // y

        def sums(i):
            x, i = products(i)
            while True:
                k, a, b, v = s.scan(i)
                if k != 'sign' or v not in '+-': return x, i
                y, i = products(b)
                x = fits(x + y) if v == '+' else x - y
                if x < 0: raise Err(6)
        return sums(i)

    def move(s, a, b, x):
        if a is not None and s.A[a]['money'] < x: raise Err(6)
        if a == b or b is not None and s.A[b]['came'] + x >= M: raise Err(5)
        if a is not None: s.A[a]['money'] -= x; s.A[a]['went'] += x; s.A[a]['moves'] += 1
        if b is not None: s.A[b]['money'] += x; s.A[b]['came'] += x; s.A[b]['moves'] += 1
        if len(s.changes) == 64: s.changes = s.changes[32:]
        s.changes.append((a, b, x))

    def money(s, x): return b'%d.%02d' % (x // 100, x % 100)
    def right(s, line, x): return line + b' ' * max(1, 30 - len(line) - len(s.money(x))) + s.money(x)
    def show(s, a): s.o += s.right(a['name'], a['money']) + b' +' + s.money(a['came']) + b' -' + s.money(a['went']) + b'\n'

    def line(s, i):
        k, a, b, _ = s.scan(i)
        if k == 'end': return
        if k != 'name': raise Err(1)
        w = s.t[a:b].decode().lower()
        A = s.A
        if w == 'open':
            k, a, b, _ = s.scan(b)
            if k != 'name': raise Err(1)
            n = s.t[a:b]
            if n in s.names: raise Err(3)
            s.names[n] = len(A)
            A.append(dict(name=n, money=0, came=0, went=0, rate=0, moves=0))
        elif w in ('in', 'out'):
            j, b = s.account(b)
            x, b = s.amount(b)
            s.move(*((None, j) if w == 'in' else (j, None)), x)
        elif w == 'move':
            j, b = s.account(b)
            l, b = s.account(b)
            x, b = s.amount(b)
            s.move(j, l, x)
        elif w == 'rate':
            j, b = s.account(b)
            k, a, b, v = s.scan(b)
            if k != 'number' or v > 100000: raise Err(5)
            A[j]['rate'] = v // 100
        elif w == 'on':
            m = re.compile(rb'[ \t]*(\d+)-(\d+)-(\d+)').match(s.t, b)
            try: d = (datetime.date(int(m[1]), int(m[2]), int(m[3])) - datetime.date(1600, 1, 1)).days
            except (ValueError, TypeError): raise Err(10)
            if d < s.day: raise Err(10)
            for x in A:
                if s.day and x['money'] * x['rate'] * (d - s.day) >= M: raise Err(5)  # the product must fit too
                y = x['money'] * x['rate'] * (d - s.day if s.day else 0) // 365000
                if y: x['money'] += y; x['came'] += y; x['moves'] += 1
            s.day, s.changes, b = d, [], m.end()
        elif w == 'undo':
            if not s.changes: raise Err(11)
            f, t, x = s.changes[-1]
            if t is not None and A[t]['money'] < x: raise Err(6)
            if t is not None: A[t]['money'] -= x; A[t]['came'] -= x; A[t]['moves'] -= 1
            if f is not None: A[f]['money'] += x; A[f]['went'] -= x; A[f]['moves'] -= 1
            s.changes.pop()
        elif w == 'show':
            j, b = s.account(b)
            s.show(A[j])
        elif w == 'list':
            for x in A: s.show(x)
            s.o += s.right(b'=', sum(x['money'] for x in A)) + b'\n'
        elif w == 'table':
            for x in A: s.o += b';'.join([x['name'], s.money(x['money']), s.money(x['came']), s.money(x['went'])]) + b'\n'
        elif w == 'plan':
            x, b = s.amount(b)
            r = []
            for want in ('sign', 'number', 'sign', 'number'):
                k, a, b, v = s.scan(b)
                r.append((k == want and (k == 'number' or v == ','), v))
            if not all(q for q, _ in r): raise Err(7)
            rate, months = r[1][1] // 100, r[3][1] // 100
            if not 0 < months <= 600: raise Err(5)
            left, paid = x, 0
            for i in range(1, months + 1):
                if left * rate >= M: raise Err(5)
                cost, part = left * rate // 12000, left if i == months else min(left, x // months)
                left, paid, l = left - part, paid + cost, b'%d' % i
                for z, column in ((cost, 16), (part, 32), (left, 48)): l += b' ' * max(1, column - len(l) - len(s.money(z))) + s.money(z)
                s.o += l + b'\n'
            s.o += s.right(b'=', paid) + b'\n'
        elif w == 'top':
            k, a, b, v = s.scan(b)
            if k != 'number': raise Err(5)
            for x in sorted(A, key=lambda x: -x['money'])[:v // 100]: s.show(x)
        elif w == 'stats':
            m = [x['money'] for x in A] or [0]
            s.o += b' '.join([b'%d' % len(A), s.money(min(m)), s.money(max(m)), s.money(sum(m) // len(m)), b'%d' % sum(x['moves'] for x in A)]) + b'\n'
        elif w == 'bars':
            u = max([x['money'] for x in A] or [0]) // 40 + 1
            for x in A: s.o += x['name'] + b' ' * max(1, 16 - len(x['name'])) + b'*' * min(40, x['money'] // u) + b'\n'
        elif w in ('find', 'note', 'code'):
            k, a, b, _ = s.scan(b)
            if k != 'text': raise Err(1)
            x = s.t[a:b]
            if s.t[b:b + 1] == b'"': b += 1
            if w == 'find':
                for y in A:
                    if x.lower() in y['name'].lower(): s.show(y)
            elif w == 'code': s.o += base64.b64encode(x) + b'\n'
            else:
                hidden = False
                for c in x:
                    c = bytes([c])
                    if hidden: s.o += b'\n' if c == b'n' else c; hidden = False
                    elif c == b'\\': hidden = True
                    else: s.o += b'\n' if c == b' ' and len(s.o) - s.o.rfind(b'\n') - 1 >= 60 else c
                s.o += b'\n'
        elif w == 'sum': s.o += b'%08x\n' % zlib.adler32(s.o)
        else: raise Err(1)
        if s.scan(b)[0] != 'end': raise Err(1)

    def run(s):
        i, n = 0, 1
        while i < len(s.t):
            try: s.line(i)
            except Err as e: return e.args[0], n, bytes(s.o)
            j = s.t.find(b'\n', i)
            i = len(s.t) if j < 0 else j + 1
            n += 1
        return 0, n, bytes(s.o)
