"""peer.py: the right of a ptr that stands in the node's own field while a loop replaces the node (#2684, a neighbour of rights.py). Compilers: /tmp/s19/{v6,p0,p2}; writes a.nl in the current folder."""
import subprocess,itertools,re,collections
T='''struct Page { no: u8, peer: Option<ptr<Page>> }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
fn end(k: Keep) -> u8 { let Keep { at, mem, life } = k; let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@no) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(mem, erase_slot<Page>(e)); finalize_domain(life); v }
export(c) fn go(c: bool, n: usize) -> u8 {
    let g0 = match try_allocate_one<Page>() { None => { return u8(255); }, Some(x) => { x }, };
    let OneBacking { allocation: m0, raw: w0 } = g0; let l0 = lifetime_domain(); let s0 = into_slot<Page>(w0); let b0 = loan_read(l0) { |s| initialize(s0, Page { no: u8(3), peer: Option<ptr<Page>>::None }, s) };
    let q = loan_read(l0) { |s| let x = ref_from_ptr(%(q1)s, b0, s); ptr_from_ref(x) };
    let q2 = loan_read(l0) { |s| let x = ref_from_ptr(%(q2)s, b0, s); ptr_from_ref(x) };
    let g1 = match try_allocate_one<Page>() { None => { let z = end(Keep { at: b0, mem: m0, life: l0 }); return u8(255); }, Some(x) => { x }, };
    let OneBacking { allocation: m1, raw: w1 } = g1; let l1 = lifetime_domain(); let s1 = into_slot<Page>(w1); let b1 = loan_read(l1) { |s| initialize(s1, Page { no: u8(3), peer: Option<ptr<Page>>::Some(q) }, s) };
    let k = loop (l = Keep { at: b1, mem: m1, life: l1 }, i = usize(0)) { if (i >= n) { break l; } else { unit };
      if (c) { %(act)s } else {
        let Keep { at, mem, life } = l; let t = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@peer) };
        match t { None => { unit }, Some(z) => { loan_read(l0) { |s| let w = ref_from_ptr(%(use)s, z, s); %(do)s } }, };
        continue(Keep { at: at, mem: mem, life: life }, i + usize(1)); } };
    let z = end(k); end(Keep { at: b0, mem: m0, life: l0 })
}
'''
A={'keep':'continue(l, i + usize(1));',
'slot':'let Keep { at, mem, life } = l; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; let y = loan_read(life) { |s| initialize(e, Page { no: u8(4), peer: Option<ptr<Page>>::Some(q2) }, s) }; continue(Keep { at: y, mem: mem, life: life }, i + usize(1));',
'store':'let Keep { at, mem, life } = l; loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@peer, Option<ptr<Page>>::Some(q2)) }; continue(Keep { at: at, mem: mem, life: life }, i + usize(1));'}
for act,q1,q2,u in itertools.product(A,('read','write'),('read','write'),('read','write')):
    open('a.nl','w').write(T%dict(act=A[act],q1=q1,q2=q2,use=u,do='store(w@no, u8(1))' if u=='write' else 'let v = read(w@no); unit')); o=[]
    for v in('v6','p0','p2'):
        p=subprocess.run(['/tmp/s19/'+v,'--check','a.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); o.append(m[1] if m else 'ok')
    wrong=u=='write' and (q1=='read' or act!='keep' and q2=='read'); print('wrong' if wrong else 'right',act,q1,q2,u,o)
