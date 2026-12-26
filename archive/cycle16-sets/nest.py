#!/usr/bin/env python3
"""nest.py NEWLANGC …: one field of an array element, when the field is itself a field of a struct inside the element (#2556).

The product of where the array comes from, how deep the field lies, what is done with it, and the index. For each right program one wrong twin: the value of the other row, or of the row before the write, is taken for proved. Right ones must be accepted, become C and hold their asserts; wrong ones must be refused."""
import collections
import itertools
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
TY = 'struct A { x: u8, y: usize }\nstruct B { a: A, k: u32 }\nstruct C { b: B, m: usize }\n'
ROW = {'B': lambda n: f'B {{ a: A {{ x: u8({n}), y: usize({n}) }}, k: u32({n}) }}'}
ROW['C'] = lambda n: f'C {{ b: {ROW["B"](n)}, m: usize({n}) }}'
PATH = {'B': ['a'], 'C': ['b', 'a']}
HELP = '''fn setn(r: ref<write,usize>, v: usize) -> usize { replace(r, v) }
fn seta(r: ref<write,A>, v: usize) -> usize { let o = replace(r@y, v); o }
fn getn(r: ref<read,usize>) -> usize { read(r) }
'''


def program(t, src, how, idx, wrong):
    L = []
    p = f'let p0 = element(t, {"i" if idx != "const" else "usize(1)"});'
    v = 'p0'
    for n, f in enumerate(PATH[t]):
        p += f' let p{n + 1} = {v}@{f};'; v = f'p{n + 1}'
    w = {'store': f'let o = read({v}@y); store({v}@y, usize(7));', 'replace': f'let o = replace({v}@y, usize(7));', 'number': f'let o = setn({v}@y, usize(7));', 'struct': f'let o = seta({v}, usize(7));',
         'whole': f'let o = read({v}@y); store({v}, A {{ x: u8(9), y: usize(7) }});'}[how]
    after = f'let q = read({v}@y);' + (f' let z = usize(20) / o;' if wrong else ' let z = if (o != usize(0)) { usize(20) / o } else { usize(0) };')
    guard = 'i < len(t)' if idx != 'const' else 'usize(1) < len(t)'
    body = f'if ({guard}) {{ {p} {w} {after} q + (if (z <= usize(20)) {{ z }} else {{ usize(0) }}) }} else {{ usize(99) }}'
    body = body.replace('q + (if (z <= usize(20)) { z } else { usize(0) })', 'if (q <= usize(9) && z <= usize(20)) { q + z } else { usize(98) }')
    rows = f'{ROW[t](4)}, {ROW[t](5)}, {ROW[t](6)}'
    if src == 'local': f = f'fn f(i: usize) -> usize {{ let a = Array<{t},3>{{{rows}}}; loan_write(a) {{ |w| let t = array_span(w); {body} }} }}\n'
    elif src == 'span': f = f'fn g(t: span<write,{t}>, i: usize) -> usize {{ {body} }}\nfn f(i: usize) -> usize {{ let a = Array<{t},3>{{{rows}}}; loan_write(a) {{ |w| g(array_span(w), i) }} }}\n'
    else:
        f = f'''fn put(t: span<write,{t}>) -> unit {{ loop (j = usize(0)) {{ if (j < len(t)) {{ store(element(t, j), {ROW[t](5)}); continue(j + usize(1)); }} else {{ break unit; }} }} }}
fn f(i: usize) -> usize {{ match try_heap_array<{t}>(usize(3)) {{ None => {{ usize(11) }}, Some(h) => {{ loan_write(h) {{ |w| put(array_span(w)) }}; let r = loan_write(h) {{ |w| let t = array_span(w); {body} }}; release_heap(h); r }}, }} }}
'''
    return TY + HELP + f + 'fn main() -> unit { let r = f(usize(1)); assert(r == usize(11)); let s = f(usize(5)); assert(s == usize(%s) || s == usize(11)); unit }\n' % ('99' if idx != 'const' else '11')


def ask(a):
    nl, t = a
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(t)
        for o in (['--check'], []):
            q = subprocess.run([nl, *o, d + '/a.nl'], capture_output=True, text=True)
            if q.returncode: return ('refused ' if o else 'no C ') + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', 'CRASH'])[1]
        open(d + '/a.c', 'w').write(q.stdout)
        q = subprocess.run(['gcc-14', '-std=c17', '-w', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/x'], capture_output=True, text=True)
        if q.returncode: return 'C does not compile'
        return 'right value' if not subprocess.run([d + '/x'], capture_output=True).returncode else 'WRONG VALUE'


def main():
    X = list(itertools.product('BC', ('local', 'span', 'heap'), ('store', 'replace', 'number', 'struct', 'whole'), ('const', 'param')))
    with ThreadPoolExecutor(3) as ex:
        for nl in sys.argv[1:]:
            for wrong in (False, True):
                P = [program(*x, wrong) for x in X]; R = list(ex.map(ask, ((os.path.abspath(nl), p) for p in P)))
                print(nl, 'wrong' if wrong else 'right', dict(collections.Counter(R)))
                seen = set()
                for x, p, r in zip(X, P, R):
                    if (r != 'right value') != wrong and r not in seen: seen.add(r); print(x, r); open(f'/tmp/nest-{r.split()[-1]}.nl', 'w').write(p)


main()
