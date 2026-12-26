# 欄の欄を、置き場所ごとに読み書きする（PR 2563 の 5094d0f5）。局所、要素、HeapArrayの要素、確保した節、入れ子3段、直和の中身。
#   python3 nestfield.py newlangc…    !!! は誤受理、Cにならない、値の違い
import sys,itertools
from ptrloan import run
T='struct R { m: u8, n: u8 }\nstruct Q { x: u8, r: R }\nstruct P { a: u8, q: Q }\nstruct Node { next: Option<ptr<Node>>, p: P }\nsum S { Has(P), No }\n'
V='P{a:u8(1),q:Q{x:u8(2),r:R{m:u8(3),n:u8(4)}}}'
ACT={ # 本体（w から）、返る値、危険な本体
'read':('let q=w@q; let r=q@r; read(r@n)',4,None),
'write':('let q=w@q; let r=q@r; store(r@n,u8(9)); let z=w@q; let y=z@r; read(y@n)',9,'let q=w@q; let r=q@r; store(r@n,u8(0)); let z=w@q; let y=z@r; u8(9) / read(y@n)'),
'whole-mid':('let q=w@q; store(w@q,Q{x:u8(5),r:R{m:u8(6),n:u8(7)}}); let r=q@r; read(r@m)',6,'let q=w@q; let r=q@r; store(w@q,Q{x:u8(5),r:R{m:u8(0),n:u8(7)}}); u8(9) / read(r@m)'),
'whole-top':(f'let q=w@q; let r=q@r; store(w,{V}); read(r@m)',3,f'let q=w@q; let r=q@r; store(w,{V.replace("u8(3)","u8(0)")}); u8(9) / read(r@m)'),
'fn':('g(w)',8,'let q=w@q; let r=q@r; store(r@m,u8(5)); let k=h(w); u8(9) / read(r@m)'),
'fn-field':('let q=w@q; let r=q@r; k(r@n); read(r@n)',8,'let q=w@q; let r=q@r; k0(r@n); u8(9) / read(r@n)'),
'swap':('let q=w@q; let r=q@r; swap(r@m,r@n); read(r@m)',4,'let q=w@q; let r=q@r; store(r@m,u8(0)); swap(r@m,r@n); u8(9) / read(r@n)'),
}
F='fn k(z: ref<write,u8>)->unit { store(z,u8(8)); unit }\nfn k0(z: ref<write,u8>)->unit { store(z,u8(0)); unit }\nfn g(w: ref<write,P>)->u8 { let q=w@q; let r=q@r; store(r@m,u8(8)); read(r@m) }\nfn h(w: ref<write,P>)->u8 { let q=w@q; let r=q@r; store(r@m,u8(0)); u8(1) }\n'
W=lambda b:f'fn at(w: ref<write,P>)->u8 {{ {b} }}\n'
end='let e=loan_exclusive_read(life){|x| destroy(p,x)}; let f=erase_slot<Node>(e); finalize_domain(life); deallocate(o,f);'
PL={
'local':lambda b,d:(f'fn go(i: usize)->u8 {{ let v={V}; loan_write(v){{|w| {b}}} }}\n' if d else W(b)+f'fn go(i: usize)->u8 {{ let v={V}; loan_write(v){{|w| at(w)}} }}\n'),
'element':lambda b,d:('' if d else W(b))+f'fn go(i: usize)->u8 {{ let t=Array<P,2>{{{V},{V}}}; loan_write(t){{|t2| let s=array_span(t2); if (i < len(s)) {{ let w=element(s,i); {b if d else "at(w)"} }} else {{ u8(99) }}}} }}\n',
'heap':lambda b,d:('' if d else W(b))+f'fn go(i: usize)->u8 {{ match try_heap_array<P>(usize(2)) {{ None => {{ u8(99) }}, Some(hh) => {{ let r0=loan_write(hh){{|t2| let s=array_span(t2); if (i < len(s)) {{ let w=element(s,i); store(w,{V}); {b if d else "at(w)"} }} else {{ u8(99) }}}}; release_heap(hh); r0 }}, }} }}\n',
'node':lambda b,d:('' if d else W(b))+f'fn go(i: usize)->u8 {{ match try_allocate_one<Node>() {{ None => {{ u8(99) }}, Some(bundle) => {{ let OneBacking{{allocation: o,raw: rw}}=bundle; let slot=into_slot<Node>(rw); let life=lifetime_domain(); let p=loan_read(life){{|s| initialize(slot,Node{{next:Option<ptr<Node>>::None,p:{V}}},s)}}; let r0=loan_read(life){{|s| let nd=ref_from_ptr(write,p,s); let w=nd@p; {b if d else "at(w)"}}}; {end} r0 }}, }} }}\n',
'payload':lambda b,d:('' if d else W(b))+f'fn go(i: usize)->u8 {{ let v=S::Has({V}); loan_write(v){{|t2| match t2 {{ No => {{ u8(99) }}, Has(w) => {{ {b if d else "at(w)"} }}, }}}} }}\n',
}
for pl,(a,(b,want,bad)),d in itertools.product(PL,ACT.items(),(1,0)):
    R=[]
    for g,body in(('ok',b),('bad',bad)):
        if body is None: continue
        t=T+F+PL[pl](body,d)+'fn main()->unit { let r=go(usize(1)); '+(f'assert(r == u8({want})); ' if g=='ok' else '')+'unit }\n'
        r=[run(k,t) for k in sys.argv[1:]]
        print('!!!' if any(x[:2]=='OK' and (g=='bad' or x!='OK') for x in r) else ' x ' if g=='ok' and r[-1]!='OK' else '   ',f'{pl}/{a}/{"直接" if d else "関数"}/{g}',r)
