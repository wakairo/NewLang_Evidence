# checked-range facts x context; each cell has a valid and an off-by-one / unguarded program
import os
O='/tmp/p/x'
A='Array<u8,8>{'+', '.join(f'u8({i+1})' for i in range(8))+'}'
def w(n,s): open(f'{O}/{n}.nl','w').write(s)
def prog(fn,call,exp): return fn+f'\nfn main() -> unit {{ let a = {A}; let x = loan_read(a) {{ |r| {call} }}; assert(x == {exp}); unit }}\n'
H='fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 {\n let s = array_span(a);\n '
rd='read(element(s, off + i))'
# guard: off<=8, i < 8-off  (relation).  BAD: i <= 8-off
for kind,op in (('ok','<'),('BAD','<=')):
    g=f'i {op} room'
    body={
     'straight':f'if (off <= usize(8)) {{ let room = usize(8) - off; if ({g}) {{ {rd} }} else {{ u8(0) }} }} else {{ u8(0) }}',
     'letsum':f'if (off <= usize(8)) {{ let room = usize(8) - off; if ({g}) {{ let k = off + i; read(element(s, k)) }} else {{ u8(0) }} }} else {{ u8(0) }}',
     'commuted':f'if (off <= usize(8)) {{ let room = usize(8) - off; if ({g}) {{ read(element(s, i + off)) }} else {{ u8(0) }} }} else {{ u8(0) }}',
     'flipped':f'if (usize(8) >= off) {{ let room = usize(8) - off; if (room {">" if kind=="ok" else ">="} i) {{ {rd} }} else {{ u8(0) }} }} else {{ u8(0) }}',
     'early':f'if (off > usize(8)) {{ return u8(0); }} else {{ unit }};\n let room = usize(8) - off;\n if ({"i >= room" if kind=="ok" else "i > room"}) {{ return u8(0); }} else {{ unit }};\n {rd}',
     'assert':f'if (off <= usize(8)) {{ let room = usize(8) - off; assert({g}); {rd} }} else {{ u8(0) }}',
     'lens':f'if (off <= len(s)) {{ let room = len(s) - off; if ({g}) {{ {rd} }} else {{ u8(0) }} }} else {{ u8(0) }}',
     'ifjoin_room':f'let room = if (off <= usize(8)) {{ usize(8) - off }} else {{ usize(0) }};\n if ({g}) {{ {rd} }} else {{ u8(0) }}',
     'inner_if':f'if (off <= usize(8)) {{ let room = usize(8) - off; if ({g}) {{ let z = if (i == usize(0)) {{ u8(1) }} else {{ u8(2) }}; {rd} }} else {{ u8(0) }} }} else {{ u8(0) }}',
     'looparound':f'if (off <= usize(8)) {{ let room = usize(8) - off; if ({g}) {{ loop (j = usize(0)) {{ if (j < usize(2)) {{ let v = {rd}; continue(j + usize(1)); }} else {{ break {rd}; }} }} }} else {{ u8(0) }} }} else {{ u8(0) }}',
    }
    for c,b in body.items(): w(f'sum_{c}_{kind}',prog(H+b+'\n}','f(r, usize(2), usize(3))','u8(6)'))
    # via helpers / containers
    w(f'sum_helperidx_{kind}',prog(f'fn at(s: ref<read,Array<u8,8>>, k: usize) -> u8 {{ if (k < usize(8)) {{ read(element(array_span(s), k)) }} else {{ u8(0) }} }}\n'+H+f'if (off <= usize(8)) {{ let room = usize(8) - off; if ({g}) {{ at(a, off + i) }} else {{ u8(0) }} }} else {{ u8(0) }}\n}}','f(r, usize(2), usize(3))','u8(6)')) if kind=='ok' else None
    w(f'sum_field_{kind}',prog('struct R { off: usize, i: usize }\nfn f(a: ref<read,Array<u8,8>>, q: R) -> u8 {\n let s = array_span(a); let R { off, i } = q;\n '+body['straight']+'\n}','f(r, R { off: usize(2), i: usize(3) })','u8(6)'))
    w(f'sum_optroom_{kind}',prog('fn room_of(off: usize) -> Option<usize> { if (off <= usize(8)) { Option<usize>::Some(usize(8) - off) } else { Option<usize>::None } }\n'+H+f'match room_of(off) {{ None => {{ u8(0) }}, Some(room) => {{ if ({g}) {{ {rd} }} else {{ u8(0) }} }}, }}\n}}','f(r, usize(2), usize(3))','u8(6)'))
# loops: write/copy patterns common in C
S='fn f(a: ref<read,Array<u8,8>>, off: usize, n: usize) -> m32 {\n let s = array_span(a);\n '
for kind,op in (('ok','<'),('BAD','<=')):
    L=f'loop (i = usize(0), t = m32(0)) {{ if (i {op} n) {{ let v = read(element(s, off + i)); continue(i + usize(1), t + m32(1)); }} else {{ break t; }} }}'
    pre='if (off <= usize(8)) { let room = usize(8) - off; if (n <= room) { '
    post=' } else { m32(0) } } else { m32(0) }\n}'
    w(f'loop_one_{kind}',prog(S+pre+L+post,'f(r, usize(2), usize(3))','m32(3)'))
    w(f'loop_two_let_{kind}',prog(S+pre+f'let c = {L.replace("<= n","< n")}; let d = {L}; c + d'+post,'f(r, usize(2), usize(3))','m32(6)'))
    w(f'loop_two_tail_{kind}',prog(S+pre+L.replace('<= n','< n').replace('break t;',f'break {L.replace("(i = ","(j = ").replace("(i ","(j ").replace("+ i)","+ j)").replace("(i +","(j +").replace("t = m32(0)","u = t").replace("t + m32","u + m32").replace("break t","break u")};')+post,'f(r, usize(2), usize(3))','m32(6)'))
    w(f'loop_down_{kind}',prog(S+f'if (n <= usize(8)) {{ loop (i = n, t = m32(0)) {{ if (i > usize(0)) {{ let v = read(element(s, i{" - usize(1)" if kind=="ok" else ""})); continue(i - usize(1), t + m32(1)); }} else {{ break t; }} }} }} else {{ m32(0) }}\n}}','f(r, usize(0), usize(3))','m32(3)'))
    w(f'loop_step2_{kind}',prog(S+f'loop (i = usize(0), t = m32(0)) {{ if (i < usize({7 if kind=="ok" else 8})) {{ let v = read(element(s, i + usize(1))); continue(i + usize(2), t + m32(1)); }} else {{ break t; }} }}\n}}','f(r, usize(0), usize(3))','m32(4)'))
    w(f'loop_cursor_{kind}',prog(S+f'let e = usize(8); loop (p = usize(0), t = m32(0)) {{ if (p < e) {{ let left = e - p; if (n {"<=" if kind=="ok" else "<= usize(1) + "+"left" if False else "<="} left) {{ if (n > usize(0)) {{ let v = read(element(s, p{" + (n - usize(1))" if kind=="ok" else " + n"})); continue(p + n, t + m32(1)); }} else {{ break t; }} }} else {{ break t; }} }} else {{ break t; }} }}\n}}','f(r, usize(0), usize(3))','m32(2)'))
    w(f'loop_count_{kind}',prog(S+f'loop (i = usize(0), k = usize(0)) {{ if (i < usize(8)) {{ if (read(element(s, i)) == u8(3)) {{ if (k < usize({8 if kind=="ok" else 9})) {{ let v = read(element(s, k)); continue(i + usize(1), k + usize(1)); }} else {{ break m32(9); }} }} else {{ continue(i + usize(1), k); }} }} else {{ break m32(1); }} }}\n}}','f(r, usize(0), usize(3))','m32(1)'))
    w(f'loop_nested_{kind}',prog(S+f'loop (i = usize(0), t = m32(0)) {{ if (i < usize(2)) {{ let u = loop (j = usize(0), q = t) {{ if (j < usize({4 if kind=="ok" else 5})) {{ let v = read(element(s, i * usize(4) + j)); continue(j + usize(1), q + m32(1)); }} else {{ break q; }} }}; continue(i + usize(1), u); }} else {{ break t; }} }}\n}}','f(r, usize(0), usize(3))','m32(8)'))
    w(f'sub_{kind}',prog(S+f'if (off <= n) {{ if (n <= usize({8 if kind=="ok" else 9})) {{ let q = subspan(s, off, n - off); if (usize(0) < len(q)) {{ let v = read(element(q, usize(0))); m32(1) }} else {{ m32(0) }} }} else {{ m32(0) }} }} else {{ m32(0) }}\n}}','f(r, usize(2), usize(3))','m32(1)'))
    w(f'sub_sub_{kind}',prog(S+f'if (off <= n) {{ if (n <= usize(8)) {{ let q = subspan(s, off, n - off); if (usize(1) < len(q)) {{ let z = subspan(q, usize(1), len(q) - usize(1)); if ({"usize(0) < len(z)" if kind=="ok" else "usize(0) <= len(z)"}) {{ let v = read(element(z, usize(0))); m32(1) }} else {{ m32(0) }} }} else {{ m32(0) }} }} else {{ m32(0) }} }} else {{ m32(0) }}\n}}','f(r, usize(2), usize(6))','m32(1)'))
