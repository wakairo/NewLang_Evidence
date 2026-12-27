import subprocess
from pathlib import Path
CELLS="let OneBacking { allocation: a, raw: r } = grant; let slot = into_slot<u8>(r); let life = lifetime_domain(); let cell = loan_read(life) { |s| initialize(slot, u8(2), s) }; "
END="let taken = loan_exclusive_read(life) { |z| destroy(cell, z) }; finalize_domain(life); deallocate(a, erase_slot<u8>(taken)); "
def m(call,end=END):return "fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(grant) => { "+CELLS+call+end+"unit } } }\n"
L="loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { %s } } }\n"
T={
'borrowed domain':"fn f(d: ref<read,LifetimeDomain>, p: ptr<u8>, n: usize) -> u8 { "+L%"let q = ref_from_ptr(read, p, d); return read(q);"+m("let v = loan_read(life) { |s| f(s, cell, usize(3)) }; assert(v == u8(2)); "),
'borrowed write':"fn f(d: ref<read,LifetimeDomain>, p: ptr<u8>, n: usize) -> u8 { "+L%"let q = ref_from_ptr(write, p, d); store(q, u8(9)); return u8(1);"+m("let v = loan_read(life) { |s| f(s, cell, usize(3)) }; assert(v == u8(1)); "),
'borrowed and own':"fn f(d: ref<read,LifetimeDomain>, p: ptr<u8>, n: usize) -> u8 { let own = lifetime_domain(); "+L%"let q = ref_from_ptr(read, p, d); let v = read(q); finalize_domain(own); return v;"+m("let v = loan_read(life) { |s| f(s, cell, usize(3)) }; assert(v == u8(2)); "),
'taken':"fn f(life: LifetimeDomain, cell: ptr<u8>, a: Allocation, n: usize) -> unit { "+L%(END+"return unit;")+m("f(life, cell, a, usize(3)); ",""),
'taken domain only':"fn f(life: LifetimeDomain, n: usize) -> unit { "+L%"finalize_domain(life); return unit;"+"fn main() -> unit { let d = lifetime_domain(); f(d, usize(2)); }\n",
'two, one kept':"fn f(d: ref<read,LifetimeDomain>, life: LifetimeDomain, n: usize) -> u8 { "+L%"finalize_domain(life); return u8(4);"+"fn main() -> unit { let d = lifetime_domain(); let e = lifetime_domain(); let v = loan_read(d) { |s| f(s, e, usize(2)) }; finalize_domain(d); assert(v == u8(4)); }\n",
'BAD never returns, borrowed':"fn f(d: ref<read,LifetimeDomain>) -> unit { loop () { continue(); } }\nfn main() -> unit { let d = lifetime_domain(); loan_read(d) { |s| f(s) }; finalize_domain(d); unit }\n",
'never returns, own':"fn f() -> unit { let d = lifetime_domain(); loop () { continue(); } }\nfn main() -> unit { unit }\n",
'never returns, used':"fn f() -> unit { let d = lifetime_domain(); loop () { loan_read(d) { |s| unit }; continue(); } }\nfn main() -> unit { unit }\n",
'BAD one Return forgets':"fn f(life: LifetimeDomain, n: usize) -> unit { loop (i = usize(0)) { if (i == usize(1)) { return unit; } else { unit }; if (i < n) { continue(i + usize(1)); } else { finalize_domain(life); return unit; } } }\nfn main() -> unit { let d = lifetime_domain(); f(d, usize(2)); }\n",
'BAD used after':"fn f(life: LifetimeDomain, n: usize) -> unit { "+L%"finalize_domain(life); return unit;"+"fn main() -> unit { let d = lifetime_domain(); f(d, usize(2)); finalize_domain(d); }\n",
'BAD cell left':"fn f(life: LifetimeDomain, cell: ptr<u8>, n: usize) -> unit { "+L%"finalize_domain(life); return unit;"+m("f(life, cell, usize(3)); deallocate(a, erase_slot<u8>(slot)); ",""),
}
for k,t in T.items():
    f=Path('/tmp/m/er.nl');f.write_text(t);o=[]
    for b in ('new11','mut_none','mut_edge','mut_place','mut_all'):
        r=subprocess.run(['/tmp/m/'+b,f],capture_output=True,text=True)
        if r.returncode:o.append(r.stderr.split('[')[1].split(']')[0] if '[' in r.stderr else str(r.returncode)+r.stderr[:80]);continue
        if 'never' in k:o.append('C');continue
        Path('/tmp/m/er.c').write_text(r.stdout);g=subprocess.run('gcc-14 -std=c17 -Wall -Wextra -Werror -Wno-unused /tmp/m/er.c -o /tmp/m/er',shell=True,capture_output=True,text=True)
        o.append('run %d'%subprocess.run(['/tmp/m/er']).returncode if not g.returncode else 'cc')
    print(f'{k:28}',o[0] if len(set(o))==1 else o)
