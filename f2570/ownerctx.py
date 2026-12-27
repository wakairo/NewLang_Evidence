# 持ち主の種類 × 置き場所（if、くり返しのbreak、match、貸出しの中など）で、受理した物がCになって動くか。main と候補の場所は中に書いてある（PR 2575）
import subprocess,re,itertools
H='struct Node { next: Option<ptr<Node>>, payload: u8 }\nstruct Part { p: ptr<Node>, a: Allocation }\nstruct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }\n'
MK={ # 作る, 名前, 終わり({m})
'Allocation':('','a','deallocate({m}, raw);'),
'Storage':('','raw','deallocate(a, {m});'),
'Domain':('let d = lifetime_domain();','d','finalize_domain({m}); deallocate(a, raw);'),
'Slot':('let s = into_slot<Node>(raw);','s','let f = erase_slot<Node>({m}); deallocate(a, f);'),
'Lease':('let s = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, payload: u8(7) }, x) }; let l = Lease { p: p, a: a, d: d };','l','let Lease { p: q, a: b, d: e } = {m}; let k = loan_exclusive_read(e) { |x| destroy(q, x) }; let f = erase_slot<Node>(k); finalize_domain(e); deallocate(b, f);'),
'OneB':('let o = OneBacking<Node> { allocation: a, raw: raw };','o','let OneBacking { allocation: b, raw: r } = {m}; deallocate(b, r);'),
'OptB':('','WHOLE','match {m} { None => { unit }, Some(z) => { let OneBacking { allocation: b, raw: r } = z; deallocate(b, r); unit }, };'),
}
IF='if (n < usize(2)) { L } else { L }'
CT={'if':'let m = '+IF+';','loopbreak':'let m = loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break X; } };','loopbreakif':'let m = loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break '+IF+'; } };',
'match':'let m = match c { None => { L }, Some(v) => { L }, };','loan':'let m = loan_write(t) { |w| '+IF+' };','loanX':'let m = loan_write(t) { |w| X };','block':'let m = { let q = '+IF+'; q };','retbr':'let m = if (n < usize(2)) { L } else { if (n < usize(3)) { L } else { let q = L; q } };','stmt':'let m0 = '+IF+'; let k = if (n < usize(5)) { u8(1) } else { u8(2) }; let m = if (k < u8(2)) { m0 } else { m0 };','decided':'let m = if (true) { L } else { L };','const':'let v5 = usize(1); let m = if (v5 < usize(2)) { L } else { L };','inlife':None}
for o,(mk,l,fin) in MK.items():
    for c,ct in CT.items():
        if not ct: continue
        ct=ct.replace('L','@').replace('X','@')
        ct=ct.replace('@',l if l!='WHOLE' else 'g')
        body=f'{mk} let t = u8(1); let c = if (n < usize(1)) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }}; {ct} {fin.replace("{m}","m")} unit'
        src=(H+'fn work(n: usize) -> unit { match try_allocate_one<Node>() { None => { unit }, Some(w) => { let OneBacking { allocation: a, raw } = w; '+body+' } } }\n' if l!='WHOLE' else H+'fn work(n: usize) -> unit { let g = try_allocate_one<Node>(); '+body+' }\n')+'fn main() -> unit { work(usize(0)); work(usize(2)); work(usize(3)); work(usize(7)); unit }\n'
        open('ctx.nl','w').write(src); R=[]
        for k in('m6','c75'):
            q=subprocess.run([f'/tmp/{k}-b/newlangc','--emit-c17-to','ctx.c','ctx.nl'],capture_output=True,text=True)
            if q.returncode: R.append(re.search(r'\[([\w-]+)\]',q.stderr)[1]); continue
            g=subprocess.run('gcc-14 -O1 -fsanitize=address,undefined ctx.c -o ctx && ./ctx',shell=True,capture_output=True,text=True); R.append('動く' if not g.returncode else 'NG '+g.stderr[:200])
        print(o,c,*R)
