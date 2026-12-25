#!/usr/bin/env python3
"""CHECK time where joins are stacked and where there are many loops (#2503, asked by C for PR 2505).

  joins.py OUT.tsv NAME=NEWLANGC [NAME=NEWLANGC ...]

All inputs are valid. Each compiler is run three times on each input, in turns, and the smallest time counts.
"""
import subprocess
import sys
import tempfile
import time

A = 'a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool'
MAIN = ('fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; '
        'let x = loan_read(a) { |r| %s(r, usize(2), usize(3), true) }; unit }\n')
wrap = lambda body, name='f': f'fn {name}({A}) -> u8 {{ let s = array_span(a); if (off <= usize(8)) {{\n{body} }} else {{ u8(0) }} }}\n'
USE = lambda v: f' if (i < {v}) {{ read(element(s, off + i)) }} else {{ u8(0) }}'
ROOM = ' let v0 = usize(8) - off;\n'


def chain(n):
    """the relation goes through n joins, one after another"""
    return wrap(ROOM + ''.join(f' let v{k + 1} = if (c) {{ v{k} }} else {{ usize(0) }};\n' for k in range(n)) + USE(f'v{n}')) + MAIN % 'f'


def same(n):
    """n joins of the same expression; every one is used at the end"""
    return wrap(''.join(f' let v{k} = if (c) {{ usize(8) - off }} else {{ usize(8) - off }};\n' for k in range(n))
                + ''.join(f' let u{k} = if (i < v{k}) {{ read(element(s, off + i)) }} else {{ u8(0) }};\n' for k in range(n)) + ' u0') + MAIN % 'f'


def nested(n):
    """n joins inside one another"""
    e = 'usize(8) - off'
    for _ in range(n):
        e = f'if (c) {{ {e} }} else {{ usize(0) }}'
    return wrap(f' let v = {e};\n' + USE('v')) + MAIN % 'f'


def facts(n):
    """n known comparisons are alive across 4 joins"""
    ps = ', '.join(f'p{k}: usize' for k in range(n))
    b = ''.join(f' assert(p{k} <= off);\n' for k in range(n)) + ROOM + ''.join(f' let v{k + 1} = if (c) {{ v{k} }} else {{ usize(0) }};\n' for k in range(4)) + USE('v4')
    return wrap(b).replace('c: bool)', f'c: bool, {ps})') + (MAIN % 'f').replace(', true)', ', true' + ', usize(1)' * n + ')')


def options(n):
    """the relation goes in and out of an Option at n joins"""
    return wrap(ROOM + ''.join(f' let o{k} = if (c) {{ Option<usize>::Some(v{k}) }} else {{ Option<usize>::None }};\n let v{k + 1} = match o{k} {{ None => {{ usize(0) }}, Some(y) => {{ y }}, }};\n'
                               for k in range(n)) + USE(f'v{n}')) + MAIN % 'f'


def functions(n):
    """n functions with 4 joins each, each called once"""
    f = ''.join(wrap(ROOM + ''.join(f' let v{k + 1} = if (c) {{ v{k} }} else {{ usize(0) }};\n' for k in range(4)) + USE('v4'), f'f{j}') for j in range(n))
    return f + ('fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)};\n'
                + ''.join(f' let x{j} = loan_read(a) {{ |r| f{j}(r, usize(2), usize(3), true) }};\n' for j in range(n)) + ' unit }\n')


LOOP = lambda k, room: (f' let t{k} = loop (j = usize(0), h = u8(0)) {{ if (j < {room}) {{ let y = read(element(s, off + j)); let m = if (h < y) {{ y }} else {{ h }}; '
                        f'continue(j + usize(1), m); }} else {{ break h; }} }};\n')


def loops(n):
    """n loops one after another, each over the part behind off"""
    return wrap(ROOM + ''.join(LOOP(k, 'v0') for k in range(n)) + ' t0') + MAIN % 'f'


def loops_plain(n):
    """n loops over the whole range: no relation is needed (accepted by the main before)"""
    return wrap(''.join(LOOP(k, 'len(s)').replace('off + j', 'j') for k in range(n)) + ' t0') + MAIN % 'f'


def loop_breaks(n):
    """n loops, each hands the relation on through its break"""
    return wrap(ROOM + ''.join(f' let v{k + 1} = loop (j = usize(0)) {{ if (j < usize(2)) {{ continue(j + usize(1)); }} else {{ break v{k}; }} }};\n' for k in range(n)) + USE(f'v{n}')) + MAIN % 'f'


def loop_joins(n):
    """one loop with n joins in its body"""
    b = ' loop (j = usize(0), h = usize(0)) { if (j < usize(4)) {\n let w0 = h % usize(8);\n' + ''.join(f' let w{k + 1} = if (c) {{ w{k} }} else {{ usize(0) }};\n' for k in range(n))
    return wrap(' let t =' + b + f' let y = read(element(s, w{n})); continue(j + usize(1), w{n}); }} else {{ break h; }} }};\n u8(1)') + MAIN % 'f'


AXES = {'join/chain': (chain, (2, 4, 5, 6, 7, 8, 16, 28)), 'join/same': (same, (2, 4, 8, 12, 14)), 'join/nested': (nested, (2, 4, 8, 16, 24, 30)), 'join/facts': (facts, (4, 16, 32, 64)),
        'join/options': (options, (2, 4, 5, 6, 7, 8, 14)), 'join/functions': (functions, (4, 8, 16, 32, 48)), 'loop/relation': (loops, (1, 2, 4, 8, 12)), 'loop/plain': (loops_plain, (1, 2, 4, 8, 12)),
        'loop/breaks': (loop_breaks, (2, 4, 5, 6, 7, 8, 24)), 'loop/joins': (loop_joins, (2, 4, 8, 16, 24))}


def main():
    cs = [x.split('=', 1) for x in sys.argv[2:]]
    print('| axis | n | ' + ' | '.join(f'{c} ms' for c, _ in cs) + ' |\n| --- | ---: |' + ' ---: |' * len(cs))
    with open(sys.argv[1], 'w') as o, tempfile.TemporaryDirectory() as d:
        print('axis', 'n', 'chars', 'compiler', 'result', 'check_ms', sep='\t', file=o)
        for name, (make, sizes) in AXES.items():
            for n in sizes:
                s = make(n)
                open(d + '/p.nl', 'w').write(s)
                best = {}
                for _ in range(3):
                    for c, path in cs:
                        t = time.perf_counter()
                        try:
                            q = subprocess.run([path, '--check', d + '/p.nl'], capture_output=True, text=True, timeout=60)
                            r = 'ok' if q.returncode == 0 else q.stderr.split('[', 1)[-1].split(']')[0]
                        except subprocess.TimeoutExpired:
                            r = 'timeout'
                        ms = (time.perf_counter() - t) * 1000
                        best[c] = (r, min(ms, best.get(c, (r, ms))[1]))
                print(f'| {name} | {n} | ' + ' | '.join(f'{best[c][1]:.0f}' + ('' if best[c][0] == 'ok' else ' ' + best[c][0]) for c, _ in cs) + ' |', flush=True)
                for c, _ in cs:
                    print(name, n, len(s), c, best[c][0], f'{best[c][1]:.1f}', sep='\t', file=o)


if __name__ == '__main__':
    main()
