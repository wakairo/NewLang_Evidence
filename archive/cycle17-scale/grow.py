#!/usr/bin/env python3
"""grow.py NEWLANGC [REPS]: how time and memory grow, one cause at a time (#2567, line 3).

  lines   N different functions of 10 lines, each called once from main: the length doubles, a body is checked once more only by its one call
  calls   one function of 20 lines, called N times from main
  depth   a chain of functions that call the one before twice: 2^N bodies stand behind the call of main
For each step: bodies = how many bodies a check that follows every call goes through. The line: twice as many lines take at most four times as long."""
import os
import statistics
import sys
import tempfile
from scale import run, say


def body(i):
    a, b, m = 3 + i % 7, 5 + i % 11, ('+', '*', '-')[i % 3]
    last = {'+': 'v + w', '*': 'v * w', '-': 'if (v > w) { v - w } else { w - v }'}[m]
    return f'''fn work{i}(s: span<read,u8>, k: usize) -> u32 {{
    loop (at = k, v = u32({i % 50})) {{
        if (at >= len(s)) {{ return v; }} else {{ unit }};
        let c = read(element(s, at));
        let w = if (c > u8({100 + i % 50})) {{ u32(c) / u32({a}) }} else {{ u32(c) % u32({b}) }};
        if (v > u32(60000)) {{ return w; }} else {{ unit }};
        let n = {{ {last} }} % u32({997 + i});
        continue(at + usize(1), n);
    }}
}}
'''


def lines(n): return ''.join(body(i) for i in range(n // 10)) + 'fn main() -> unit {\n    let a = Array<u8,4>{u8(1), u8(200), u8(3), u8(120)};\n' + ''.join(f'    let r{i} = loan_read(a) {{ |r| work{i}(array_span(r), usize(0)) }};\n' for i in range(n // 10)) + '    unit\n}\n'
def calls(n): return body(1) + body(2).replace('let c =', 'let q = work1(s, at);\n        let c =') + 'fn main() -> unit {\n    let a = Array<u8,4>{u8(1), u8(200), u8(3), u8(120)};\n' + ''.join(f'    let r{i} = loan_read(a) {{ |r| work2(array_span(r), usize({i % 3})) }};\n' for i in range(n)) + '    unit\n}\n'
def depth(n): return 'fn f0(x: u32) -> u32 { if (x > u32(1000)) { x / u32(2) } else { x + u32(1) } }\n' + ''.join(f'fn f{i}(x: u32) -> u32 {{ let a = f{i - 1}(x); let b = f{i - 1}(a); if (a < b) {{ a }} else {{ b }} }}\n' for i in range(1, n + 1)) + f'fn main() -> unit {{ let r = f{n}(u32(1)); unit }}\n'


def main():
    nl, reps = os.path.abspath(sys.argv[1]), int((sys.argv + [3])[2]) if len(sys.argv) > 2 else 3
    print('| cause | step | lines | bodies | result | s | times the step before | MB |\n| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |')
    for name, make, steps, bodies in (('lines', lines, (125, 250, 500, 1000), lambda n: 2 * (n // 10) + 1), ('calls', calls, (1, 2, 4, 8, 16, 32, 64, 120), lambda n: 2 * n + 4), ('depth', depth, range(1, 13), lambda n: 2 ** (n + 1) + 2 ** (n + 2) - n)):
        before = None
        for n in steps:
            with tempfile.TemporaryDirectory() as d:
                t = make(n)
                open(d + '/p.nl', 'w').write(t)
                R = [run([nl, '--check', d + '/p.nl']) for _ in range(reps)]
            s = statistics.median(r[1] for r in R)
            print(f'| {name} | {n} | {t.count(chr(10))} | {bodies(n)} | {say(R[0][0], R[0][3])} | {s:.3f} | {f"{s / before:.1f}" if before else ""} | {max(r[2] for r in R):.0f} |', flush=True)
            before = s if not R[0][0] else None
            if name != 'lines' and R[0][0]: break


main()
