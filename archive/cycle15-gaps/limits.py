#!/usr/bin/env python3
"""limits.py NEWLANGC: the largest size that is accepted, for the shapes of the table of limits."""
import subprocess
import sys
M = 'fn main() -> unit { unit }\n'
J = lambda n, g, s=', ': s.join(g(i) for i in range(n))
S = {
    'early returns, or branches in a row, in one function': lambda n: 'fn f(x: u8) -> u8 { ' + J(n, lambda i: f'if (x == u8({i})) {{ return u8(1); }} else {{ unit }};', ' ') + ' x }\n',
    'fields of a struct': lambda n: 'struct S { ' + J(n, lambda i: f'f{i}: u8') + ' }\nfn f(s: ref<read,S>) -> u8 { read(s@f0) }\n',
    'variants of a sum': lambda n: 'sum Q { ' + J(n, lambda i: f'V{i}') + ' }\nfn f(q: Q) -> u8 { match q { ' + J(n, lambda i: f'V{i} => {{ u8(1) }},', ' ') + ' } }\n',
    'values carried by a loop': lambda n: 'fn f(n: usize) -> usize { loop (i = usize(0)' + J(n - 1, lambda i: f', a{i} = usize(1)', '') + ') { if (i < n) { continue(i + usize(1)' + J(n - 1, lambda i: f', a{i}', '') + '); } else { break i; } } }\n',
    'else-if, one inside the other': lambda n: 'fn f(x: u8) -> u8 { ' + J(n, lambda i: f'if (x == u8({i})) {{ u8(1) }} else {{ ', '') + 'x' + ' }' * n + ' }\n',
    'functions in a file': lambda n: J(n - 1, lambda i: f'fn g{i}(x: u8) -> u8 {{ x }}\n', ''),
    'parameters of a function': lambda n: 'fn f(' + J(n, lambda i: f'p{i}: u8') + ') -> u8 { p0 }\n',
    'let of a name, in one file': lambda n: 'fn f(x: u8) -> u8 { ' + J(n, lambda i: f'let a{i} = x;', ' ') + ' x }\n',
}
ok = lambda s: not subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s + M, text=True, capture_output=True).returncode
for k, g in S.items():
    lo, hi = 1, 3000
    while lo + 1 < hi:
        m = (lo + hi) // 2
        lo, hi = (m, hi) if ok(g(m)) else (lo, m)
    print(f'| {k} | {lo} |')
