import subprocess
P='struct Node { p: u8, q: u8 }\nstruct Pair { a: u8, b: u8 }\n'
def A(d='d',own=True,body='',n='0'):
    return f"match try_allocate_one<Node>() {{ None => {{ unit }}, Some(g{n}) => {{ "+(f"let {d} = lifetime_domain(); " if own else '')+f"let OneBacking {{ allocation, raw }} = g{n}; let a{n} = allocation; let s{n} = into_slot<Node>(raw); let p{n} = loan_read({d}) {{ |s| initialize(s{n}, Node {{ p: x, q: x }}, s) }}; {body} let e{n} = loan_exclusive_read({d}) {{ |z| destroy(p{n}, z) }}; let r{n} = erase_slot<Node>(e{n}); deallocate(a{n}, r{n}); "+(f"finalize_domain({d}); " if own else '')+"unit }, };\n"
L=lambda b,i='i':f"loop ({i} = usize(0)) {{ if ({i} < n) {{ {b} continue({i} + usize(1)); }} else {{ break unit; }} }};\n"
cases={
 'plain':L(A()),
 'domain-outside':'let d = lifetime_domain();\n'+L(A(own=False))+'finalize_domain(d);\n',
 'outer-node-held':A(body=L(A('d1',n='1'))),
 'outer-node-held-shared-domain':A(body=L(A('d',False,n='1'))),
 'outer-node-noalloc-loop':A(body=L("loan_write(t) { |r| store(r, x) };")),
 'outer-node-read-in-loop':A(body=L("let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@p) }; loan_write(t) { |r| store(r, v) };")),
 'outer-node-write-in-loop':A(body=L("loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); store(r@p, x) };")),
 'outer-raw-held':"match try_allocate_one<Node>() { None => { unit }, Some(g0) => { let OneBacking { allocation, raw } = g0; let a0 = allocation; "+L(A('d1',n='1'))+" deallocate(a0, raw); unit }, };\n",
 'outer-grant-held':"match try_allocate_one<Node>() { None => { unit }, Some(g0) => { "+L(A('d1',n='1'))+"let OneBacking { allocation, raw } = g0; deallocate(allocation, raw); unit }, };\n",
 'outer-slot-held':"match try_allocate_one<Node>() { None => { unit }, Some(g0) => { let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw); "+L(A('d1',n='1'))+" let r0 = erase_slot<Node>(s0); deallocate(a0, r0); unit }, };\n",
 'outer-array':'let xs = [x, x];\n'+L(A()),
 'outer-struct':'let k = Pair { a: x, b: x };\n'+L(A()),
 'count-u8-loop':"loop (i = u8(0)) { if (i < u8(3)) { "+A()+" continue(i + u8(1)); } else { break unit; } };\n",
 'two-params':"loop (i = usize(0), c = x) { if (i < n) { "+A()+" continue(i + usize(1), c); } else { break unit; } };\n",
 'break-value':"let z = loop (i = usize(0)) { if (i < n) { "+A()+" continue(i + usize(1)); } else { break x; } };\n",
 'after-node':A()+L(A('d1',n='1')),
}
for k,b in cases.items():
    open(k+'.nl','w').write(P+'fn f(x: u8, n: usize) -> u8 {\nlet t = u8(1);\n'+b+'t }\nfn main() -> unit { let r = f(u8(1), usize(2)); unit }\n')
    q=subprocess.run(['/tmp/n52/newlangc',k+'.nl'],capture_output=True,text=True); print(k,q.returncode,q.stderr[:170].strip())
