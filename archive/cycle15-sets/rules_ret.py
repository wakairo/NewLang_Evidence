#!/usr/bin/env python3
"""rules_ret.py NEWLANGC: return inside a loop, small rules in pairs that the random sets do not hold (#2548)."""
import subprocess
import sys
import re
H = 'fn main() -> unit { unit }\n'
AT = 'fn at(s: span<read,u8>, i: usize) -> bool { if (i < len(s)) { read(element(s, i)) == u8(7) } else { false } }\n'
O = 'Option<HeapArray<u8>>'
L = 'fn f(h: HeapArray<u8>, n: usize) -> ' + O + ' {\n loop (i = usize(0)) {\n if (i < n) {\n%s continue(i + usize(1)); }\n else { break unit; } };\n release_heap(h);\n ' + O + '::None }\n'
S = 'sum Pos { At(usize), Missing, }\n'
P = [
    ('return while it is lent', AT + L % (' let y = loan_read(h) { |r| at(array_span(r), i) };\n if (y) { return ' + O + '::Some(h); } else { unit };\n'), AT + L % (' loan_read(h) { |r| if (at(array_span(r), i)) { return ' + O + '::Some(h); } else { unit } };\n')),
    ('the result has the declared type', S + 'fn f(n: usize) -> Pos {\n loop (i = usize(0)) { if (i < n) { if (i == usize(3)) { return Pos::At(i); } else { unit }; continue(i + usize(1)); } else { break unit; } };\n Pos::Missing }\n',
     S + 'fn f(n: usize) -> Pos {\n loop (i = usize(0)) { if (i < n) { if (i == usize(3)) { return i; } else { unit }; continue(i + usize(1)); } else { break unit; } };\n Pos::Missing }\n'),
    ('a match on the result knows both variants', S + 'fn g(n: usize) -> Pos {\n loop (i = usize(0)) { if (i < n) { if (i == usize(3)) { return Pos::At(i); } else { unit }; continue(i + usize(1)); } else { break unit; } };\n Pos::Missing }\nfn f(n: usize) -> usize { match g(n) { At(j) => { if (j != usize(0)) { usize(9) / j } else { usize(1) } }, Missing => { usize(0) }, } }\n',
     S + 'fn g(n: usize) -> Pos {\n loop (i = usize(0)) { if (i < n) { if (i == usize(3)) { return Pos::At(i); } else { unit }; continue(i + usize(1)); } else { break unit; } };\n Pos::Missing }\nfn f(n: usize) -> usize { match g(n) { At(j) => { usize(9) / (j) }, Missing => { usize(0) }, } }\n'.replace('(j)', 'j')),
    ('every round returns: nothing after the loop is reached with the owner gone', 'fn f(h: HeapArray<u8>, n: usize) -> ' + O + ' {\n loop (i = usize(0)) { if (i < n) { return ' + O + '::Some(h); } else { break unit; } };\n release_heap(h);\n ' + O + '::None }\n',
     'fn f(h: HeapArray<u8>, n: usize) -> ' + O + ' {\n loop (i = usize(0)) { if (i < n) { return ' + O + '::Some(h); } else { release_heap(h); break unit; } };\n release_heap(h);\n ' + O + '::None }\n'),
    ('what the returning edge changed does not reach the next round', 'fn f(n: usize, z: usize) -> Pos {\n let m = usize(4);\n loop (i = usize(0)) { if (i < n) { if (i == z) { loan_write(m) { |w| store(w, usize(0)) };\n return Pos::At(m); } else { unit };\n let q = usize(8) / m;\n continue(i + usize(1)); } else { break unit; } };\n Pos::Missing }\n' + S,
     'fn f(n: usize, z: usize) -> Pos {\n let m = usize(4);\n loop (i = usize(0)) { if (i < n) { if (i == z) { loan_write(m) { |w| store(w, usize(0)) } } else { unit };\n let q = usize(8) / m;\n continue(i + usize(1)); } else { break unit; } };\n Pos::Missing }\n' + S)]


def check(s):
    q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s + H, capture_output=True, text=True)
    return 'accepted' if not q.returncode else (re.search(r'\[([^]]+)\]', q.stderr) or ['', q.stderr[:60]])[1]


if __name__ == '__main__':
    print('| rule | right | wrong |\n| --- | --- | --- |')
    for n, g, w in P: print(f'| {n} | {check(g)} | {check(w).replace("accepted", "ACCEPTED")} |')
