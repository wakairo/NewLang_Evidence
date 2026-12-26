import subprocess,sys
C=sys.argv[1]
T="""struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }
struct Node { next: Option<ptr<Node>>, payload: u8 }
fn end(l: Lease) -> unit {
    let Lease { p, a, d } = l;
    let e = loan_exclusive_read(d) { |x| destroy(p, x) };
    let f = erase_slot<Node>(e); finalize_domain(d); deallocate(a, f); unit
}
fn work(n: usize) -> unit {
    match try_allocate_one<Node>() { None => { unit }, Some(bundle) => {
        let OneBacking { allocation, raw } = bundle;
        let s = into_slot<Node>(raw); let life = lifetime_domain();
        let p = loan_read(life) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, payload: u8(7) }, x) };
        let l = Lease { p: p, a: allocation, d: life };
        BODY
        end(m); unit } }
}
fn main() -> unit { work(usize(1)); unit }
"""
H="""struct Buf { data: HeapArray<u8> }
"""
V={'plain':"let m = l;",'both':"let m = if (n < usize(2)) { l } else { l };",'rename one':"let m = if (n < usize(2)) { l } else { let q = l; q };",
'rename both':"let m = if (n < usize(2)) { let q = l; q } else { let q = l; q };",
'unit effect':"let m = l; let z = if (n < usize(2)) { u8(1) } else { u8(2) };",
'rebuild':"let m = if (n < usize(2)) { l } else { let Lease { p, a, d } = l; Lease { p: p, a: a, d: d } };",
'match':"let m = match checked_add(n, usize(1)) { None => { l }, Some(z) => { l }, };"}
for k,v in V.items():
    open('/tmp/o.nl','w').write(T.replace('BODY',v))
    r=[subprocess.run([C]+a+['/tmp/o.nl'],capture_output=True,text=True) for a in (['--check'],[])]
    print(k,r[0].returncode,r[1].returncode,r[0].stderr.strip()[:200])
import os
print('---- run and negatives')
for k in ('both','rename one','rename both'):
    for n in ('usize(1)','usize(5)'):
        open('/tmp/o.nl','w').write(T.replace('BODY',V[k]).replace('work(usize(1))',f'work({n})'))
        c=subprocess.run([C,'/tmp/o.nl'],capture_output=True,text=True).stdout;open('/tmp/o.c','w').write(c)
        g=subprocess.run(['/usr/bin/gcc-14','-std=c17','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','/tmp/o.c','-o','/tmp/o'],capture_output=True,text=True)
        r=subprocess.run(['/tmp/o'],capture_output=True,text=True);print(k,n,g.returncode,g.stderr[:200],r.returncode,r.stderr[:200])
N={'one arm ends it':"let m = if (n < usize(2)) { l } else { end(l); l };",
'use l after':"let m = if (n < usize(2)) { l } else { l }; end(l);",
'arm keeps it':"if (n < usize(2)) { let q = l; unit } else { unit }; let m = l;",
'node destroyed in one arm':"let m = if (n < usize(2)) { l } else { let Lease { p, a, d } = l; let e = loan_exclusive_read(d) { |x| destroy(p, x) }; let f = erase_slot<Node>(e); finalize_domain(d); deallocate(a, f); l };",
'one arm writes the node, then divides by the old value':"let m = if (n < usize(2)) { l } else { let old = loan_read(life) { |x| let r = ref_from_ptr(write, p, x); replace(r@payload, u8(0)) }; l };",
'link written in one arm, stale pointer':"let m = if (n < usize(2)) { l } else { let z = p; l }; let q = p;"}
for k,v in N.items():
    open('/tmp/o.nl','w').write(T.replace('BODY',v));r=subprocess.run([C,'/tmp/o.nl'],capture_output=True,text=True);print(k,r.returncode,r.stderr.strip()[:150])
