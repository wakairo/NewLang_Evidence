#!/usr/bin/env python3
"""scale.py NEWLANGC [REPS] [NAME …]: the frozen examples of #2567, from CHECK to values.

For each program: time and memory of --check and of --emit-c-library (which checks too; the line is on this one), the median of REPS
runs (3), one at a time. Then the C is compiled by GCC 14 and Clang without a warning, and run against answers from elsewhere:
book.nl against ref_book.py, web.nl against ref_web.py and the original parser, twice.nl against the original parser for each half,
calls-*.nl against the same formulas in Python. The library runs under UBSan and, in a second run, ASan."""
import ctypes as c
import json
import os
import random
import re
import resource
import statistics
import subprocess
import sys
import tempfile
import threading
import time
D = os.path.dirname(os.path.abspath(__file__))
STOP_S, STOP_GB = 120, 12  # where a run is ended; far beyond the lines
LINES = {'web': (10, 1024), 'book': (10, 1024), 'twice': (10, 1024), 'calls-3x5': (1, 1024), 'calls-2x8': (1, 1024)}


def run(cmd):
    def limits():
        resource.setrlimit(resource.RLIMIT_AS, (STOP_GB << 30, STOP_GB << 30))
    t = time.time()
    with tempfile.TemporaryFile() as e:
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=e, preexec_fn=limits)
        k = threading.Timer(STOP_S, p.kill)
        k.start()
        _, st, ru = os.wait4(p.pid, 0)
        k.cancel()
        p.returncode = os.waitstatus_to_exitcode(st)
        t = time.time() - t
        e.seek(0)
        return p.returncode, t, ru.ru_maxrss / 1024, e.read().decode(errors='replace')


def say(rc, e):
    if not rc: return 'ok'
    m = re.search(r'\[([A-Z0-9-]+)\]', e)
    return m[1] if m else f'stopped ({rc})'


# ---- the answers
def bytes_in(s): return (c.c_uint8 * max(1, len(s))).from_buffer_copy(s or b'\0')


def book_text(r):
    names = r.sample(['bank', 'Ann', 'bob', 'Cat_1', '_x', 'dora', 'e', 'long_name_of_an_account', 'ANN', 'z9'], r.randint(1, 9))
    r.shuffle(names)
    first = names[:r.randint(1, len(names))]
    odd = r.choice((0, 0, .02))  # how often something is wrong
    now = [2000, 1, 1]
    num = lambda: r.choice([str(r.randint(0, 9)), f'{r.randint(0, 5000)}.{r.randint(0, 99):02}', f'{r.randint(1, 99)}.5', '2', '100', '3.'] + ['18446744073709551615', '0'] * (r.random() < odd))
    who = lambda: 'nobody' if r.random() < odd else r.choice(first)

    def amount(d=0):
        if d > 2 or r.random() < .5: return r.choice([num(), num(), num(), who()]) if r.random() >= odd else r.choice(['', ')', '+', '((1)', '1/0', '9999999999*9999999999'])
        if r.random() < .3: return f'({amount(d + 1)})'
        return amount(d + 1) + r.choice([' + ', '*', '/', '+'] + [' - '] * (r.random() < .2)) + amount(d + 1)
    L = [f'open {n}' for n in first]
    for n in first: L.append(f'in {n} {r.randint(100, 9999)}.{r.randint(0, 99):02}')
    for _ in range(r.choice((3, 12, 40, 90))):
        k = r.random()
        if k < .2: L.append(f'in {who()} {amount()}')
        elif k < .3: L.append(f'out {r.choice(first)} 0.{r.randint(10, 99)}')
        elif k < .45 and len(first) > 1: L.append('move %s %s' % tuple(r.sample(first, 2)) + f' {r.choice([f"{r.randint(0, 3)}.5", f"{first[0]}/ 7"])}')
        elif k < .5: L.append(f'rate {who()} {r.randint(0, 2000 if r.random() < odd else 1000)}')
        elif k < .56:
            now = [now[0] + r.randint(0, 3), r.randint(1, 12), r.choice([r.randint(1, 28), r.randint(1, 28), 30 if odd else 28, 31 if odd else 1])] if r.random() >= odd else [1999, 2, 29]
            L.append('on %d-%02d-%02d' % tuple(now))
            now[0] += 1
        elif k < .63: L.append(f'in {first[0]} 1\nundo' if r.random() >= odd else 'undo')
        elif k < .92: L.append(r.choice(['list', 'table', 'stats', 'bars', 'sum', f'top {r.randint(0, 5)}', f'show {first[0]}', f'find "{r.choice(["a", "N", "_", "", "zz"])}"', f'plan {num()} + 1, {r.randint(0, 90)}, {r.randint(1, 30)}']))
        else: L.append(r.choice(['note', 'code', 'NOTE']) + ' "' + ''.join(r.choice(['word ', 'x', '\\n', '\\"', '\\\\', 'é ', 'longer ']) for _ in range(r.randint(0, 30))) + '"' + r.choice(['', ' # end', ' ']))
    if r.random() < .1: L.append(r.choice(['close x', 'open', 'list x', '"', 'open 5', 'note x', 'top x', 'plan 5 3 1', 'on 2024-13-01']))
    return ('\n'.join(L) + r.choice(['', '\n', '\n\n'])).encode()


def try_book(f, count, seed):
    from ref_book import Book
    seen = {}
    for i in range(count):
        s = book_text(random.Random(f'{seed}/{i}'))
        e, line, out = Book(s).run()
        for room in {200000, len(out) // 2}:
            to, n = (c.c_uint8 * room)() if room else (c.c_uint8 * 1)(), (c.c_size_t * 3)()
            got = f.book_run(bytes_in(s), c.c_size_t(len(s)), to, c.c_size_t(room), n)
            if room == 200000: assert (got, n[2], bytes(to[:n[0]]), n[1]) == (e, line, out, 0), (i, got, e, n[2], line, s.decode())
            else: assert b' sum' in s or b'\nsum' in s or b'NOTE' in s or b'note' in s or (got == e and n[0] <= room and out.startswith(bytes(to[:n[0]]))), (i, 'short', s)
        seen[e] = seen.get(e, 0) + 1
    return f'{count} books, results {dict(sorted(seen.items()))}'


def try_web(f, count, seed):
    import ref_web as w
    U = c.c_size_t
    r = random.Random(seed)
    N = {}

    def ask(name, *a, room=4000):
        to, g = (c.c_uint8 * room)(), getattr(f, name)
        g.restype = c.c_int64
        n = g(*a, to, U(room))
        return bytes(to[:n]) if n >= 0 else n

    def same(k, a, b, *what):
        assert a == b, (k, a, b, what)
        N[k] = N.get(k, 0) + 1

    def text(parts, n=8): return b''.join(r.choice(parts) for _ in range(r.randint(0, n)))
    P = [b'/', b'/', b'a', b'bc', b'.', b'..', b'/../', b'/./', b'%41', b'%2e', b'%', b'%00', b'%2F', b'?x', b'~', b'\xe3']
    Q = [b'a', b'=', b'&', b'b=1', b'a=x+y', b'&a=%31', b'; ', b';a=2', b'+', b'%4', b'ab']
    for _ in range(count):
        s = r.choice([b'/', b'/', b'']) + text(P)
        z = b'xy ' + s + b' HTTP'
        p = w.path(s)
        same('path', ask('web_path', bytes_in(z), U(len(z)), U(3), U(len(s))), -1 if p is None else p, s)
        s, name, m = text(Q), r.choice([b'a', b'ab', b'b']), r.choice([b'&', b';'])
        v = w.value(s, m, name)
        z = b'?' + s + b' '
        same('value', ask('web_value', bytes_in(z), U(len(z)), U(1), U(1 + len(s)), c.c_uint8(m[0]), bytes_in(name), U(len(name))), -1 if v is None else v, s, m, name)
        s = bytes(r.choice(b'aZ09-._~ /%\xff<>&"\'') for _ in range(r.randint(0, 30)))
        same('encode', ask('web_encode', bytes_in(s), U(len(s))), w.encode(s))
        same('escape', ask('web_escape', bytes_in(s), U(len(s))), w.escape(s))
        same('chunk', ask('web_chunk', bytes_in(s * 9), U(len(s) * 9)), w.chunk(s * 9))
        t = b'\n'.join(r.choice([b'/', b'/user/:id', b'/user/:id/file/*', b'/a/b', b'/:x', b'/:x/:y', b'/static/*']) for _ in range(r.randint(1, 6))) + r.choice([b'', b'\n'])
        s = r.choice([b'/', b'/user/7', b'/user//file/x', b'/user/7/file/a/b', b'/a/b', b'/a', b'/static/', b'/a/', b'', b'x'])
        f.web_route.restype = c.c_int64
        same('route', f.web_route(bytes_in(t), U(len(t)), bytes_in(s), U(len(s))), w.route(t, s), t, s)
        s, word = text([b'gzip', b'Close', b', ', b',', b';q=1', b' ', b'keep-alive', b'x']), r.choice([b'gzip', b'close', b'x'])
        f.web_has.restype = f.web_is.restype = f.web_changed_since.restype = c.c_bool
        same('has', f.web_has(bytes_in(s), U(len(s)), U(0), U(len(s)), bytes_in(word), U(len(word))), w.has(s, word), s, word)
        same('is', f.web_is(bytes_in(s), U(len(s)), U(0), U(len(s)), bytes_in(word), U(len(word))), s.lower() == word)
        g = r.choice([b'', b'bytes=', b'bytes', b'x=']) + text([b'0', b'5', b'-', b'12', b'99999999999999999999', b',', b'-7'], 4)
        body, now, close = bytes(r.randrange(256) for _ in range(r.choice([0, 1, 13, 400]))), r.choice([0, 86399, 951782400, 4107542399, r.randrange(2**33), 253402300799]), r.random() < .5
        places, z = (c.c_uint64 * 2)(), b'Range: ' + g + b'\r\n'
        h, first, k = w.head(g, body, now, close)
        same('head', (ask('web_head', bytes_in(z), U(len(z)), U(7), U(7 + len(g)), bytes_in(body), U(len(body)), c.c_uint64(now), c.c_bool(close), places), *places), (h, first, k), g, len(body), now)
        s = w.formatdate(now, usegmt=True).encode()
        if r.random() < .3: s = bytes(r.choice(b'0159 aJ') if r.random() < .06 else x for x in s)[:r.choice([29, 29, 28])]
        for d in (-1, 0, 1):
            if now + d >= 0: same('date', f.web_changed_since(bytes_in(s), U(len(s)), U(0), U(len(s)), c.c_uint64(now + d)), w.changed_since(s, now + d), s, now)
    return ', '.join(f'{k} {v}' for k, v in N.items())


def try_calls(f, name):
    if name == 'calls-3x5':
        def limit(x): return min(1000, max(3, x))
        def smooth(a, b, d): return (limit(a) + limit(b) + limit(d)) // 3
        def edge(a, b): l, m = smooth(a, a, b), smooth(a, b, b); r = smooth(b, l, m); return m - l if l < m else r
        def corner(a, b): h, v = edge(a, b), edge(b, a); return max(edge(h, v), h)
        def tile(a): p, q = corner(a, 7), corner(9, a); r = corner(p, q); return p if r > 500 else r
        def top(a): x = tile(a); y = tile(x); z = tile(y); return y if x == z else z
        A = [(a,) for a in [*range(3000), 2**31, 2**32 - 1]]
    else:
        def digit(x): return x - 48 if 48 <= x <= 57 else x % 10
        def pair(x, y): return max(digit(x), digit(y))
        def four(x, y): a = pair(x, y); b = pair(y, a); return x if a == b else b
        def eight(x, y): a = four(x, y); b = four(a, y); return b - a if a < b else a
        def row(x, y): a = eight(x, y); b = eight(y, a); return a if b > 4 else b
        def up(x): return x + 50 if x < 200 else x
        def block(x, y): a = row(x, y); b = row(up(a), y); return b if a != b else y
        def page(x, y): a = block(x, y); return max(a, block(y, a))
        def book(x, y): a = page(x, y); b = page(a, up(y)); return 1 if a == b else b
        def top(x, y): a = book(x, y); return max(a, book(y, a))
        A = [(x, y) for x in range(0, 256, 5) for y in range(256)]
    T = c.c_uint32 if name == 'calls-3x5' else c.c_uint8
    f.calls_run.restype = T
    for a in A: assert f.calls_run(*map(T, a)) == top(*a), a
    return f'{len(A)} calls'


def child(so, name, count, seed):
    f = c.CDLL(so)
    print(try_book(f, count, seed) if name == 'book' else try_web(f, count, seed) if name == 'web' else try_calls(f, name))


# ---- compile and run
def sh(*a, env=None): return subprocess.run(a, capture_output=True, text=True, env={**os.environ, **(env or {})}, timeout=600)


def parser(d, half, cc, name):
    """The port in the C at d against the original: compare.c for 066d2b1e (twice), four.c for the version with the later changes (web)."""
    W = ['-std=gnu17', '-w', '-O1', f'-I{d}', f'-I{D}/port/8' if name == 'web' else f'-I{D}/port'] + (['-g', '-fsanitize=address,undefined', '-fno-sanitize-recover=all'] if cc == 'gcc-14' else [])
    e = open(f'{D}/port/{"8/" if name == "web" else ""}entry_p2.c').read()
    if half: e = re.sub(r'\b(phr_\w+_pk)\b', r'\1_2', e)
    open(d + '/lib.c', 'w').write(e + '\n#include "pank.c"\n#include "pank_extern.c"\n')
    if name == 'twice': q = sh(cc, *W, D + '/port/compare.c', D + '/port/original.c', d + '/lib.c', '-o', d + '/t')
    else:
        N = 'phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data'.split()
        for v, src in ('c0_', D + '/port/8/picohttpparser.c'), ('p2_', d + '/lib.c'):
            q = sh(cc, *W, *[f'-D{n}={v}{n}' for n in N], '-c', src, '-o', f'{d}/{v}.o')
            if q.returncode: return 'does not compile: ' + q.stderr[:300]
        q = sh(cc, *W, '-DVERSIONS=X(c0_) X(p2_)', D + '/port/8/four.c', d + '/c0_.o', d + '/p2_.o', '-o', d + '/t')
    if q.returncode: return 'does not compile: ' + q.stderr[:300]
    q = sh(d + '/t', *(['2567', '20000'] if name == 'web' else []))
    return ('same as the original' if not q.returncode else 'DIFFERS ') + ('' if not q.returncode else (q.stdout + q.stderr)[-300:])


def values(nl, name, count):
    out = []
    with tempfile.TemporaryDirectory() as d:
        h = ['--c-header', D + '/port/8/phr_out.h'] if name in ('web', 'twice') else []
        for mode in ('check', 'assume'):
            q = subprocess.run([nl, '--contracts=' + mode, '--emit-c-library', d + '/pank', f'{D}/{name}.nl', *h], capture_output=True, text=True)
            if q.returncode: return 'no C ' + say(q.returncode, q.stderr)
            files = [d + '/pank.c'] + ([d + '/pank_extern.c'] if h else [])
            for cc in ('gcc-14', 'clang'):
                q = sh(cc, '-std=c17', '-O2', '-Wall', '-Wextra', '-Werror', '-I' + d, f'-I{D}/port/8', '-fsyntax-only', d + '/pank.c')
                if q.returncode: out.append(f'{mode} {cc}: WARNING {q.stderr[:200]}')
                if h: out += [f'{mode} {cc} parser{" 2" if half else ""}: {parser(d, half, cc, name)}' for half in range(2 if name == 'twice' else 1)]
                if name == 'twice': continue
                for flags, env in (['-O2'], {}), (['-O1', '-g', '-fsanitize=address,undefined', '-fno-sanitize-recover=all'], {'ASAN_OPTIONS': 'detect_leaks=0'}):
                    if len(flags) > 1:
                        if cc == 'clang': continue
                        env['LD_PRELOAD'] = sh(cc, '-print-file-name=libasan.so').stdout.strip()
                    q = sh(cc, '-std=gnu17', '-w', '-shared', '-fPIC', *flags, '-I' + d, f'-I{D}/port/8' if name == 'web' else f'-I{D}/port', *files, '-o', d + '/l.so')
                    if q.returncode: out.append(f'{mode} {cc}: does not compile {q.stderr[:200]}'); continue
                    q = sh(sys.executable, __file__, '--child', d + '/l.so', name, str(count), 'frozen', env=env)
                    out.append(f'{mode} {cc} {flags[0]}: ' + (q.stdout.strip() if not q.returncode else 'WRONG ' + q.stderr[-600:]))
    good = [x for x in out if not re.search('WRONG|DIFFERS|WARNING|does not', x)]
    return f'{len(good)} of {len(out)} runs right' + (f' ({good[-1]})' if len(good) == len(out) else ': ' + ' / '.join(x for x in out if x not in good)[:900])


def main():
    if sys.argv[1] == '--child': return child(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
    nl, reps, names = os.path.abspath(sys.argv[1]), int((sys.argv + [3])[2]) if len(sys.argv) > 2 else 3, sys.argv[3:] or list(LINES)
    print('| program | lines | --check: result | s | MB | CHECK and C: result | s | MB | line | values |\n| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | --- |')
    for n in names:
        h = ['--c-header', D + '/port/8/phr_out.h'] if n in ('web', 'twice') else []
        with tempfile.TemporaryDirectory() as d:
            cells = []
            for cmd in ([nl, '--check', f'{D}/{n}.nl'], [nl, '--emit-c-library', d + '/pank', f'{D}/{n}.nl', *h]):
                R = [run(cmd) for _ in range(reps)]
                cells += [say(R[0][0], R[0][3]), f'{statistics.median(r[1] for r in R):.2f}', f'{max(r[2] for r in R):.0f}']
        s, mb = LINES[n]
        ok = cells[3] == 'ok' and float(cells[4]) <= s and float(cells[5]) <= mb
        print(f'| {n} | {sum(1 for _ in open(f"{D}/{n}.nl"))} | ' + ' | '.join(cells) + f' | {"met" if ok else "NOT met"} ({s} s, {mb} MB) | {values(nl, n, 300) if cells[3] == "ok" else ""} |', flush=True)


if __name__ == '__main__': main()
