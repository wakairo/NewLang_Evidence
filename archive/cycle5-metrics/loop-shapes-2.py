import subprocess,itertools
src=open('g.py').read().split("cases={")[0]; exec(src)
def run(k,t):
    open(k+'.nl','w').write(t); q=subprocess.run(['/tmp/n52/newlangc',k+'.nl'],capture_output=True,text=True); print(k,q.returncode,q.stderr[:150].strip())
def prog(b,params='x: u8, n: usize',call='u8(1), usize(2)',decl='',pre='',main=''):
    return P+decl+f'fn f({params}) -> u8 {{\nlet t = u8(1);\n'+b+f't }}\nfn main() -> unit {{ {main} let r = f({call}); unit }}\n'
run('ref-param',prog(L(A()+"store(w, x);"),'x: u8, n: usize, w: ref<write,u8>','u8(1), usize(2), w',main='let k = u8(0); loan_write(k) { |w| let r0 = f0(w); unit };').replace('let r = f(u8(1), usize(2), w);','').replace('fn main','fn f0(w: ref<write,u8>) -> u8 { f(u8(1), usize(2), w) }\nfn main'))
for ty,lit in(('u16','u16(1)'),('i64','i64(1)'),('usize','usize(1)'),('bool','true'),('u8','u8(1)')):
    a=A().replace('Node','N2').replace('p: x, q: x',f'p: {lit}, q: {lit}')
    run('type-'+ty,prog(L(a),decl=f'struct N2 {{ p: {ty}, q: {ty} }}\n'))
    b=f"match try_allocate_one<{ty}>() {{ None => {{ unit }}, Some(g) => {{ let d = lifetime_domain(); let OneBacking {{ allocation, raw }} = g; let a = allocation; let s0 = into_slot<{ty}>(raw); let p = loan_read(d) {{ |s| initialize(s0, {lit}, s) }}; let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let r = erase_slot<{ty}>(e); deallocate(a, r); finalize_domain(d); unit }}, }};\n"
    run('scalar-'+ty,prog(L(b)))
run('domain-type-outer-after-dead',prog(A()+A()+L(A())))
run('literal-entry',prog(L(A()).replace('i < n','i < usize(3)')))
run('main-direct',P+'fn main() -> unit { let x = u8(1); '+L(A()).replace('i < n','i < usize(3)')+'unit }\n')
run('total',prog("let r9 = loop (i = usize(0), c = u8(0)) { if (i < n) { let v = match try_allocate_one<Node>() { None => { u8(9) }, Some(g0) => { let OneBacking { allocation, raw } = g0; deallocate(allocation, raw); u8(1) }, }; continue(i + usize(1), v); } else { break c; } };\n"))
run('opt-local',prog("let o = Option::None<u8>;\n"+L(A())))
run('none-arm-break',prog(L(A().replace('None => { unit }','None => { break unit; }'))))
run('none-arm-return',prog(L(A().replace('None => { unit }','None => { return u8(9); }'))))
run('none-arm-continue',prog(L(A().replace('None => { unit }','None => { continue(i + usize(1)); }'))))
run('continue-in-arms',prog("loop (i = usize(0)) { if (i < n) { "+A().replace('None => { unit }','None => { continue(i + usize(1)); }').replace('unit }, };','continue(i + usize(1)); }, }')+" } else { break unit; } };\n"))
