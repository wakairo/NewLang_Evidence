#!/usr/bin/env python3
"""rules_own.py NEWLANGC: small pairs for sums that carry an owner (#2535, #2533). Only CHECK. A pair says something when the right unit is accepted.

The first group follows from the ordinary rules of owners. The second group is what #2533 leaves out of this version: accepting one is not a false acceptance."""
import re
import subprocess
import sys
S = 'sum R { Done(usize), Back(HeapArray<u8>), }\nfn give(h: HeapArray<u8>, ok: bool) -> R {\n if (ok) { release_heap(h);\n R::Done(usize(1)) }\n else { R::Back(h) } }\n'
F = lambda b: S + 'fn f(h: HeapArray<u8>, ok: bool) -> usize {\n' + b + ' }\n'
END = ' match r { Done(x) => { x }, Back(p) => { release_heap(p);\n usize(2) }, }'
GOOD = F(' let r = give(h, ok);\n' + END)
SAFE = [
 ('the pattern throws the owner away', GOOD, F(' let r = give(h, ok);\n match r { Done(x) => { x }, Back(_) => { usize(2) }, }')),
 ('the result is not used', GOOD, F(' let r = give(h, ok);\n usize(2)')),
 ('the result is thrown away by a statement', GOOD, F(' give(h, ok);\n usize(2)')),
 ('taken apart twice', GOOD, F(' let r = give(h, ok);\n let v =' + END + ';\n' + END)),
 ('a second name', F(' let r = give(h, ok);\n let q = r;\n' + END.replace('match r', 'match q')), F(' let r = give(h, ok);\n let q = r;\n let v =' + END + ';\n' + END.replace('match r', 'match q'))),
 ('returned in one arm only', F(' let r = give(h, ok);\n match r { Done(x) => { return x; }, Back(p) => { release_heap(p);\n return usize(2); }, }'), F(' let r = give(h, ok);\n match r { Done(x) => { return x; }, Back(p) => { return usize(2); }, }')),
 ('built without an owner', F(' let r = R::Done(usize(1));\n release_heap(h);\n' + END), F(' let r = R::Done(usize(1));\n' + END)),
 ('built with the same owner twice', F(' let r = R::Back(h);\n' + END), F(' let r = R::Back(h);\n let q = R::Back(h);\n let v =' + END + ';\n' + END.replace('match r', 'match q'))),
 ('the arms leave different owners', F(' let r = if (ok) { give(h, ok) }\n else { R::Back(h) };\n' + END), F(' let r = if (ok) { give(h, ok) }\n else { R::Done(usize(1)) };\n' + END)),
 ('released outside the match', GOOD, F(' let r = give(h, ok);\n let v = match r { Done(x) => { x }, Back(p) => { usize(2) }, };\n release_heap(h);\n v')),
 ('given while it is lent', F(' let k = loan_read(h) { |r| len(array_span(r)) };\n let r = give(h, ok);\n' + END), F(' let r = loan_read(h) { |r| give(h, ok) };\n' + END)),
 ('a range kept past the call', F(' let k = loan_read(h) { |r| len(array_span(r)) };\n let r = give(h, ok);\n' + END), F(' let k = loan_read(h) { |r| array_span(r) };\n let r = give(h, ok);\n' + END)),
 ('a missing arm', GOOD, F(' let r = give(h, ok);\n match r { Done(x) => { x }, }')),
 ('the length of the one that came back', F(' let r = give(h, ok);\n match r { Done(x) => { x }, Back(p) => { let e = loan_read(p) { |q| if (usize(0) < len(array_span(q))) { usize(read(element(array_span(q), usize(0)))) } else { usize(3) } };\n release_heap(p);\n e }, }'),
  F(' let r = give(h, ok);\n match r { Done(x) => { x }, Back(p) => { let e = loan_read(p) { |q| usize(read(element(array_span(q), usize(0)))) };\n release_heap(p);\n e }, }')),
]
LATER = [
 ('a field', GOOD, S + 'struct Box { r: R }\nfn f(b: Box) -> usize {\n let Box { r } = b;\n' + END + ' }\n'),
 ('a borrowed match', GOOD, F(' let r = give(h, ok);\n let k = loan_read(r) { |q| match q { Done(x) => { usize(1) }, Back(p) => { usize(2) }, } };\n' + END)),
 ('replace through a reference', GOOD, F(' let r = give(h, ok);\n let q = loan_write(r) { |w| replace(w, R::Done(usize(1))) };\n let v =' + END + ';\n' + END.replace('match r', 'match q'))),
 ('an array element', GOOD, F(' let a = Array<R,1>{give(h, ok)};\n usize(1)')),
 ('Result', GOOD, 'fn f(h: HeapArray<u8>, ok: bool) -> usize {\n let r = if (ok) { release_heap(h);\n Result<usize, HeapArray<u8>>::Ok(usize(1)) }\n else { Result<usize, HeapArray<u8>>::Err(h) };\n match r { Ok(x) => { x }, Err(p) => { release_heap(p);\n usize(2) }, } }\n'),
 ('a state of a loop', GOOD, F(' let r = loop (i = usize(0), q = give(h, ok)) { if (i < usize(2)) { continue(i + usize(1), q); }\n else { break q; } };\n' + END)),
]
def ok(s):
    q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s + 'fn main() -> unit { unit }\n', capture_output=True, text=True)
    return q.returncode == 0, (re.search(r'\[([^]]+)\]', q.stderr) or ['', q.stderr[:60]])[1]


if __name__ == '__main__':
    for t, L in (('owners', SAFE), ('left out of this version', LATER)):
        n = [0, 0, 0]
        print(f'| {t} | right | wrong |\n| --- | --- | --- |')
        for name, a, b in L:
            (x, i), (y, j) = ok(a), ok(b)
            n[0] += x and not y; n[1] += not x and not y; n[2] += y
            print(f"| {name} | {'accepted' if x else i} | {'ACCEPTED' if y else j} |")
        print(f'{len(L)}: {n[0]} shown, {n[1]} no evidence, {n[2]} accepted\n')
