#!/usr/bin/env python3
"""rules16.py NEWLANGC …: pairs for rules that the evaluator does not judge (#2558): refs of elements and of their fields, and return beside a loan."""
import re
import subprocess
import sys
P = 'struct P { a: u8, b: u32 }\n'
M = 'fn main() -> unit { let a = Array<P,2>{P { a: u8(1), b: u32(2) }, P { a: u8(3), b: u32(4) }}; BODY unit }\n'
W = lambda b: P + 'fn work(t: span<write,P>, i: usize) -> unit { if (i < len(t)) { let p = element(t, i); ' + b + ' } else { unit } }\n' + M.replace('BODY', 'loan_write(a) { |w| work(array_span(w), usize(1)) };')
RULES = {
    'the ref of a read range is a read ref': (P + 'fn get(p: ref<read,P>) -> u8 { read(p@a) }\nfn f(t: span<read,P>, i: usize) -> u8 { if (i < len(t)) { get(element(t, i)) } else { u8(0) } }\n' + M.replace('BODY', 'let x = loan_read(a) { |w| f(array_span(w), usize(1)) }; assert(x == u8(3));'),
                                              P + 'fn put(p: ref<write,P>) -> unit { store(p@a, u8(1)) }\nfn f(t: span<read,P>, i: usize) -> unit { if (i < len(t)) { put(element(t, i)) } else { unit } }\n' + M.replace('BODY', 'loan_read(a) { |w| f(array_span(w), usize(1)) };')),
    'a write ref may be read by a function': (P + 'fn get(p: ref<read,P>) -> u8 { read(p@a) }\nfn f(t: span<write,P>, i: usize) -> u8 { if (i < len(t)) { get(element(t, i)) } else { u8(0) } }\n' + M.replace('BODY', 'let x = loan_write(a) { |w| f(array_span(w), usize(1)) }; assert(x == u8(3));'),
                                              P + 'fn get(p: ref<read,u32>) -> u32 { read(p) }\nfn f(t: span<write,P>, i: usize) -> u32 { if (i < len(t)) { let p = element(t, i); get(p@a) } else { u32(0) } }\n' + M.replace('BODY', 'let x = loan_write(a) { |w| f(array_span(w), usize(1)) };')),
    'the type of the field': (W('store(p@b, u32(9))'), W('store(p@b, u8(9))')),
    'a field that exists': (W('store(p@a, u8(9))'), W('store(p@c, u8(9))')),
    'the ref ends with the loan': (P + M.replace('BODY', 'let x = loan_read(a) { |w| let p = element(array_span(w), usize(1)); read(p@a) }; assert(x == u8(3));'),
                                   P + M.replace('BODY', 'let p = loan_read(a) { |w| element(array_span(w), usize(1)) }; let x = read(p@a);')),
    'the ref of a field ends with the loan': (P + M.replace('BODY', 'let x = loan_read(a) { |w| let p = element(array_span(w), usize(1)); let y = read(p@b); y }; assert(x == u32(4));'),
                                              P + M.replace('BODY', 'let p = loan_read(a) { |w| let q = element(array_span(w), usize(1)); q@b }; let x = read(p);')),
    'match on an element, by value': ('fn f(t: span<read,Option<u8>>, i: usize) -> u8 { if (i < len(t)) { match read(element(t, i)) { None => { u8(0) }, Some(v) => { v }, } } else { u8(9) } }\nfn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(5))}; let x = loan_read(a) { |w| f(array_span(w), usize(1)) }; assert(x == u8(5)); unit }\n',
                                      'fn f(t: span<read,Option<u8>>, i: usize) -> u8 { if (i <= len(t)) { match read(element(t, i)) { None => { u8(0) }, Some(v) => { v }, } } else { u8(9) } }\nfn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(5))}; let x = loan_read(a) { |w| f(array_span(w), usize(1)) }; unit }\n'),
    'match on the ref of an element (25.2b, 26.14)': ('fn f(t: span<write,Option<u8>>, i: usize) -> unit { if (i < len(t)) { match element(t, i) { None => { unit }, Some(v) => { store(v, u8(7)) }, } } else { unit } }\nfn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(5))}; loan_write(a) { |w| f(array_span(w), usize(1)) }; let x = loan_read(a) { |w| match read(element(array_span(w), usize(1))) { None => { u8(0) }, Some(v) => { v }, } }; assert(x == u8(7)); unit }\n',
                                                      'fn f(t: span<read,Option<u8>>, i: usize) -> unit { if (i < len(t)) { match element(t, i) { None => { unit }, Some(v) => { store(v, u8(7)) }, } } else { unit } }\nfn main() -> unit { let a = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(5))}; loan_read(a) { |w| f(array_span(w), usize(1)) }; unit }\n'),
    'no return out of a loan': ('struct Q { data: HeapArray<u8>, m: usize }\nfn f(q: ref<write,Q>) -> Option<usize> { let m = read(q@m); if (m != usize(0)) { store(q@m, m - usize(1)); return Option<usize>::Some(m); } else { return Option<usize>::None; } }\nfn main() -> unit { match try_heap_array<u8>(usize(1)) { None => { unit }, Some(h) => { let q = Q { data: h, m: usize(2) }; let r = loan_write(q) { |w| f(w) }; let Q { data, m } = q; release_heap(data); assert(m == usize(1)); unit }, } }\n',
                               'struct Q { data: HeapArray<u8>, m: usize }\nfn f(h: HeapArray<u8>) -> Option<usize> { let q = Q { data: h, m: usize(2) }; loan_write(q) { |w| let m = read(w@m); if (m != usize(0)) { store(w@m, usize(0)); return Option<usize>::Some(m); } else { unit }; unit }; let Q { data, m } = q; release_heap(data); Option<usize>::None }\nfn main() -> unit { match try_heap_array<u8>(usize(1)) { None => { unit }, Some(h) => { let r = f(h); unit }, } }\n')}
if __name__ == '__main__':
    print('| rule | ' + ' | '.join(f'right, {c.split("/")[-1]} | wrong, {c.split("/")[-1]}' for c in sys.argv[1:]) + ' |\n| --- |' + ' --- | --- |' * (len(sys.argv) - 1))
    for k, v in RULES.items():
        out = []
        for c in sys.argv[1:]:
            for s in v:
                q = subprocess.run([c, '/dev/stdin'], input=s, capture_output=True, text=True)
                m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
                out.append('accepted' if not q.returncode else ('no C ' if q.returncode == 4 else '') + (m[1] if m else 'CRASH'))
        print(f'| {k} | ' + ' | '.join(out) + ' |')
