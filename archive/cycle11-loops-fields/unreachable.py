#!/usr/bin/env python3
"""unreachable.py NEWLANGC [NEWLANGC ...]: arms that contradict an earlier check, with a wrong operation inside (#2509, PR 2512).

No run reaches the operation, so every program here is safe. The twin changes the earlier limit, so that the arm is reached; it must be refused."""
import itertools
import subprocess
import sys

READ = {'field': 'p@a', 'one read': 'v', 'taken apart': '{ let P { a, b } = p; a }', 'local': 'x'}
FIRST = {'assert': 'assert({v} < T({k})); {body}', 'if': 'if ({v} < T({k})) {{ {body} }} else {{ T(0) }}', 'if, early return': 'if ({v} < T({k})) {{ unit }} else {{ return T(0); }}; {body}'}
SECOND = {'other arm': 'if ({v} < T(9)) {{ T(0) }} else {{ {op} }}', 'first arm': 'if ({v} >= T(9)) {{ {op} }} else {{ T(0) }}'}
OP = {'u8': {'add': 'T(250) + {v}', 'subtract': 'T(8) - {v}'}, 'usize': {'add': 'usize(18446744073709551610) + {v}', 'subtract': 'T(8) - {v}', 'index': 'read(element(t, {v}))'}}


def make(T, read, first, second, op, k):
    v = READ[read]
    body = FIRST[first].format(v=v, k=k, body=SECOND[second].format(v=v, op=OP[T][op].format(v=v)))
    body = ('let v = p@a; ' if read == 'one read' else 'let x = p@a; ' if read == 'local' else '') + body
    return (f'struct P {{ a: T, b: T }}\nfn f(p: P, t: span<read,usize>) -> T {{ {body} }}\n'
            f'fn main() -> unit {{ let c = Array<usize,4>{{usize(1), usize(2), usize(3), usize(4)}}; let r = loan_read(c) {{ |q| f(P {{ a: T(2), b: T(1) }}, array_span(q)) }}; assert(r == T(0)); unit }}\n').replace('T(', T + '(').replace(': T', ': ' + T).replace('-> T', '-> ' + T)


def check(c, s):
    q = subprocess.run([c, '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
    return 'ok' if q.returncode == 0 else q.stderr[q.stderr.find('['):].split(']')[0][1:]


READ.pop('local')
C = sys.argv[1:]
total = {c: [0, 0, 0, 0, 0] for c in C}


def alone(s):
    return s[:s.index('fn main()')] + 'fn main() -> unit { unit }\n'

for T in OP:
    for k in itertools.product(READ, FIRST, SECOND, OP[T]):
        safe = [check(c, make(T, *k, 5)) for c in C]
        for c, r in zip(C, safe):
            total[c][0] += 1
            total[c][1] += r == 'ok'
            total[c][2] += check(c, make(T, *k, 200)) == 'ok'
            total[c][3] += check(c, alone(make(T, *k, 5))) == 'ok'
            total[c][4] += check(c, alone(make(T, *k, 200))) == 'ok'
        if len(set(safe)) > 1:
            print(T, *k, *safe, sep=' | ')
for c in C:
    print(c, 'programs {}, safe accepted {}, twins accepted {}; with an empty main: safe {}, twins {}'.format(*total[c]))
