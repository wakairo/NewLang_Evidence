"""Rows 12b, 14c, 29, 8-1 (elements) of the table, with no word written by hand. usage: more_rows.py NEWLANGC..."""
import sys,subprocess
P='struct R { k: usize, n: u8 }\n'
G='export(c) fn go(nonnull x: span<read,u8>, nonnull y: span<read,u8>, c: bool, a: u8) -> u8 { '
HB='struct B { data: HeapArray<u8>, k: usize }\nfn f(a: HeapArray<u8>, b: HeapArray<u8>, c: bool) -> B { if (c) { release_heap(b); B { data: a, k: usize(7) } } else { release_heap(a); B { data: b, k: usize(1) } } }\n'
HG='export(c) fn go(c: bool) -> u8 { match try_heap_array<u8>(usize(%d)) { None => { u8(0) }, Some(a) => { match try_heap_array<u8>(usize(%d)) { None => { release_heap(a); u8(0) }, Some(b) => { let B { data: d, k: k } = f(a, b, c); let v = loan_read(d) { |r| read(element(array_span(r), k)) }; release_heap(d); v }, } }, } }\n'
C='fn f(a: u8) -> u8 { if (a * u8(1) < u8(50)) { a } else { u8(0) } }\n'
T=[('12b place and array of one result, chosen together',HB+HG%(8,2),HB+HG%(2,8)),
('12b place in the longer or the shorter span','fn f(x: span<read,u8>, y: span<read,u8>, c: bool) -> Option<usize> { if (c) { if (len(x) >= usize(1)) { Option<usize>::Some(len(x) - usize(1)) } else { Option<usize>::None } } else { Option<usize>::None } }\n'+G+'match f(x, y, c) { None => { u8(0) }, Some(i) => { read(element(x, i)) }, } }\n','fn f(x: span<read,u8>, y: span<read,u8>, c: bool) -> Option<usize> { if (c) { if (len(x) >= usize(1)) { Option<usize>::Some(len(x) - usize(1)) } else { Option<usize>::None } } else { Option<usize>::None } }\n'+G+'match f(x, y, c) { None => { u8(0) }, Some(i) => { read(element(y, i)) }, } }\n'),
('14c a condition that is an expression, checked by the caller','fn f(a: u8) -> u8 { if (a % u8(7) == u8(3)) { a } else { u8(0) } }\n'+G+'let z = f(a); if (z <= u8(50)) { z + u8(200) } else { u8(0) } }\n','fn f(a: u8) -> u8 { if (a % u8(7) == u8(3)) { a } else { u8(0) } }\n'+G+'let z = f(a); if (z <= u8(50)) { z + u8(210) } else { u8(0) } }\n'),
('14c a < 50 itself, a case of its own','fn f(a: u8) -> u8 { if (a < u8(50)) { u8(1) } else { u8(200) } }\n'+G+'if (a < u8(50)) { f(a) + u8(250) } else { u8(0) } }\n','fn f(a: u8) -> u8 { if (a < u8(50)) { u8(1) } else { u8(200) } }\n'+G+'if (a < u8(50)) { u8(0) } else { f(a) + u8(250) } }\n')]
for n,g,b in T:
    o=[]
    for s in(g,b):
        for v in sys.argv[1:]:
            open('/tmp/m/_.nl','w').write(s); r=subprocess.run([v,'--check','/tmp/m/_.nl'],capture_output=True,text=True)
            o.append('accept' if r.returncode==0 else (r.stderr+r.stdout).split(']')[0].split('[')[-1])
    k=len(sys.argv)-1; print(n,'| right:',*o[:k],'| wrong:',*o[k:])
