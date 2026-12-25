#!/usr/bin/env python3
"""loop_copy.py NEWLANGC [...]: copy_elements together with a loop (#2517). Pairs that differ in one place; main calls nothing that can fail."""
import subprocess
import re
import sys

COUNT = '''fn f(d: span<write,u8>, s: span<read,u8>, n: usize) -> unit {
 if (n <= len(d)) { if (n <= len(s)) {
 let k = loop (i = usize(0), m = n) { if (i < usize(3)) { if (m > usize(1)) { continue(i + usize(1), %s); } else { break m; } } else { break %s; } };
 copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), %s)) } else { unit } } else { unit } }
'''
ONE = '''fn f(d: span<write,u8>, s: span<read,u8>, n: usize) -> unit {
 if (n <= len(d)) { if (%s) {
 let k = loop (i = usize(0), m = n) { if (i < usize(3)) { if (m > usize(1)) { continue(i + usize(1), usize(1)); } else { break m; } } else { break m; } };
 copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), k)) } else { unit } } else { unit } }
'''
STALE = '''fn f(d: span<write,usize>, s: span<read,usize>, t: span<read,u8>) -> u8 {
 if (len(d) == usize(2)) { if (len(s) == usize(2)) {
 let k0 = read(element(d, usize(0)));
 if (k0 < len(t)) {
 loop (i = usize(0), a = u8(0)) { if (i < usize(2)) {
 %s
 copy_elements(d, s);
 continue(i + usize(1), b); } else { break a; } } } else { u8(0) } } else { u8(0) } } else { u8(0) } }
'''
AFTER = '''fn f(d: span<write,usize>, s: span<read,usize>, t: span<read,u8>) -> u8 {
 if (len(d) == usize(2)) { if (len(s) == usize(2)) {
 let k0 = read(element(d, usize(0)));
 if (k0 < len(t)) {
 let z = loop (i = usize(0), a = u8(0)) { if (i < usize(2)) { copy_elements(d, s); continue(i + usize(1), a); } else { break a; } };
 %s } else { u8(0) } } else { u8(0) } } else { u8(0) } }
'''
MAIN = 'fn main() -> unit { unit }\n'
P = [('the same count on both sides', COUNT % ('usize(1)', 'm', 'k'), COUNT % ('usize(1)', 'm', 'n')),
     ('both lengths are checked', ONE % 'n <= len(s)', ONE % 'len(s) >= usize(0)'),
     ('an old index in the next turn', STALE % 'let b = read(element(t, k0));', STALE % 'let b = read(element(t, read(element(d, usize(0)))));'),
     ('an old index after the loop', AFTER % 'read(element(t, k0))', AFTER % 'read(element(t, read(element(d, usize(0)))))'),
     ('the index is checked again', STALE % 'let x = read(element(d, usize(0))); let b = if (x < len(t)) { read(element(t, x)) } else { a };',
      STALE % 'let x = read(element(d, usize(0))); let b = if (x <= len(t)) { read(element(t, x)) } else { a };')]


def run(c, s):
    q = subprocess.run([c, '--check', '/dev/stdin'], input=s + MAIN, capture_output=True, text=True)
    return 'accepted' if not q.returncode else 'CRASH' if q.returncode < 0 else (re.search(r'\w+\)\[[^]]+\]', q.stderr) or [q.stderr[:60]])[0]


bad = 0
for c in sys.argv[1:]:
    print(c, '| pair | safe | wrong |', '| --- | --- | --- |', sep='\n')
    for n, a, b in P:
        x, y = run(c, a), run(c, b)
        bad += y == 'accepted' or 'CRASH' in (x, y)
        print(f'| {n} | {x} | {y} |')
print('accepted and wrong, or crashed:', bad)
sys.exit(bad > 0)
