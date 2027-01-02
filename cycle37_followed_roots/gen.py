import subprocess,itertools,sys
T="""struct N { k: u8, next: Option<ptr<N>> }
struct M { v: u16 }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain }
struct Two { r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain }
struct Half { r: ptr<N>, a: Allocation }
sum MaybeHalf { No, Yes(Half), }
"""
NO="Option<ptr<N>>::None"
def prog(f,b,link=NO,q="N"):
    init="N { k: u8(2), next: %s }"%NO if q=="N" else "M { v: u16(2) }"
    return T+f+"""fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(g) => { match try_allocate_one<%s>() { None => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, Some(h) => {
let OneBacking { allocation: a, raw: ra } = g; let OneBacking { allocation: b, raw: rb } = h; let d = lifetime_domain(); let s1 = into_slot<N>(ra); let s2 = into_slot<%s>(rb);
let q = loan_read(d) { |t| initialize(s2, %s, t) }; let r = loan_read(d) { |t| initialize(s1, N { k: u8(1), next: %s }, t) };
%s }, } }, } }
"""%(q,q,init,link,b)
def e(r,a,x='x',ty='N'): return "let %s = loan_exclusive_read(d) { |w| destroy(%s, w) }; deallocate(%s, erase_slot<%s>(%s)); "%(x,r,a,ty,x)
A="r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain"
SOME="Option<ptr<N>>::Some(q)"
both=e('r','a')+e('q','b','y')+"finalize_domain(d)"
GET="let n = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@next) }; "
P={
'linked':("fn f(%s) -> unit { %s }\n"%(A,both),"f(r, q, a, b, d)",SOME),
'typed':("fn f(%s) -> unit { %s }\n"%(A.replace("q: ptr<N>","q: ptr<M>"),e('r','a')+e('q','b','y','M')+"finalize_domain(d)"),"f(r, q, a, b, d)",NO,"M"),
'via_link':("fn f(r: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain) -> unit { "+GET+"match n { None => { unit }, Some(q) => { "+both+" }, } }\n","f(r, a, b, d)",SOME),
'maybe':("fn f(x1: Half, m: MaybeHalf, d: LifetimeDomain) -> unit { let Half { r, a } = x1; "+e('r','a')+"match m { No => { unit }, Yes(h) => { let Half { r: q, a: b } = h; "+e('q','b','y')+"}, }; finalize_domain(d) }\n","f(Half { r: r, a: a }, MaybeHalf::Yes(Half { r: q, a: b }), d)"),
'own_half':("fn f(o: Own, h: Half) -> unit { let Own { r, a, d } = o; let Half { r: q, a: b } = h; "+both+" }\n","f(Own { r: r, a: a, d: d }, Half { r: q, a: b })"),
'cond':("fn f(%s, c: bool) -> unit { if (c) { %s } else { %s } }\n"%(A,both,e('q','b','y')+e('r','a')+"finalize_domain(d)"),"f(r, q, a, b, d, true)"),
'early':("fn f(%s, c: bool) -> unit { %s if (c) { finalize_domain(d); return unit; } else { unit }; finalize_domain(d) }\n"%(A,e('r','a')+e('q','b','y')),"f(r, q, a, b, d, true)"),
'loads':("fn f(%s) -> u8 { let s = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); let z = ref_from_ptr(read, q, t); wrapping_add(read(w@k), read(z@k)) }; %s; s }\n"%(A,both),"let z = f(r, q, a, b, d); unit"),
'helperslot':("fn e(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain { "+e('r','a')+"d }\nfn f(%s) -> unit { finalize_domain(e(q, b, e(r, a, d))) }\n"%A,"f(r, q, a, b, d)"),
'destroy2':("fn x2(r: ptr<N>, d: ref<read, LifetimeDomain>) -> u8 { let w = ref_from_ptr(read, r, d); read(w@k) }\nfn f(%s) -> u8 { let s = loan_read(d) { |t| wrapping_add(x2(r, t), x2(q, t)) }; %s; s }\n"%(A,both),"let z = f(r, q, a, b, d); unit"),
'oneloan':("fn f(%s) -> unit { loan_exclusive_read(d) { |w| let x = destroy(r, w); let y = destroy(q, w); deallocate(a, erase_slot<N>(x)); deallocate(b, erase_slot<N>(y)) }; finalize_domain(d) }\n"%A,"f(r, q, a, b, d)"),
'store_then':("fn f(%s) -> unit { loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@next, Option<ptr<N>>::Some(q)) }; %s }\n"%(A,both),"f(r, q, a, b, d)"),
'unlink_then':("fn f(%s) -> unit { loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@next, %s) }; %s }\n"%(A,NO,both),"f(r, q, a, b, d)",SOME),
'wrap':("fn g0(%s) -> unit { %s }\nfn f(%s) -> unit { g0(r, q, a, b, d) }\n"%(A,both,A),"f(r, q, a, b, d)"),
'swapargs':("fn f(%s) -> unit { %s }\n"%(A,both),"f(q, r, b, a, d)",SOME),
'link2':("fn f(r: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain) -> unit { "+GET+e('r','a')+"match n { None => { unit }, Some(q) => { "+e('q','b','y')+"}, }; finalize_domain(d) }\n","f(r, a, b, d)",SOME),
}
both_q=e('q','b','y')+'finalize_domain(d);'

def dom(body,g="") : return body
P.update({
'early2':("fn f(%s, c: bool) -> u8 { %s if (c) { finalize_domain(d); return u8(1); } else { unit }; finalize_domain(d); u8(2) }\n"%(A,e('r','a')+e('q','b','y')),"let z = f(r, q, a, b, d, true); unit"),
'early_mid':("fn f(%s, c: bool) -> u8 { %s if (c) { %s return u8(1); } else { unit }; %s u8(2) }\n"%(A,e('r','a'),both_q,both_q),"let z = f(r, q, a, b, d, true); unit"),
'cond_order':("fn f(%s, c: bool) -> unit { if (c) { %s } else { %s }; finalize_domain(d) }\n"%(A,(e('r','a')+e('q','b','y'))[:-2],(e('q','b','y')+e('r','a'))[:-2]),"f(r, q, a, b, d, true)"),
'maybe_dom':("fn f(m: MaybeHalf, n: MaybeHalf, d: LifetimeDomain) -> unit { match m { No => { unit }, Yes(h) => { let Half { r, a } = h; "+e('r','a')+"}, }; match n { No => { unit }, Yes(h) => { let Half { r: q, a: b } = h; "+e('q','b','y')+"}, }; finalize_domain(d) }\n","f(MaybeHalf::Yes(Half { r: r, a: a }), MaybeHalf::Yes(Half { r: q, a: b }), d)"),
'ret_halves':("fn e2(h: Half, d: LifetimeDomain) -> LifetimeDomain { let Half { r, a } = h; "+e('r','a')+"d }\nfn f(h: Half, g: Half, d: LifetimeDomain) -> unit { finalize_domain(e2(g, e2(h, d))) }\n","f(Half { r: r, a: a }, Half { r: q, a: b }, d)"),
'scoped':("fn e2(r: ptr<N>, a: Allocation, w: ref<write, LifetimeDomain>) -> unit { let x = destroy(r, w); deallocate(a, erase_slot<N>(x)) }\nfn f(%s) -> unit { loan_exclusive_read(d) { |w| e2(r, a, w); e2(q, b, w) }; finalize_domain(d) }\n"%A,"f(r, q, a, b, d)"),
'storages':("struct St { x: Storage, y: Storage }\nfn f(r: ptr<N>, q: ptr<N>, d: LifetimeDomain) -> St { let x = loan_exclusive_read(d) { |w| destroy(r, w) }; let y = loan_exclusive_read(d) { |w| destroy(q, w) }; finalize_domain(d); St { x: erase_slot<N>(x), y: erase_slot<N>(y) } }\n","let St { x, y } = f(r, q, d); deallocate(a, x); deallocate(b, y)"),
'slots':("struct St { x: EmptySlot<N>, y: EmptySlot<N> }\nfn f(r: ptr<N>, q: ptr<N>, d: LifetimeDomain) -> St { let x = loan_exclusive_read(d) { |w| destroy(r, w) }; let y = loan_exclusive_read(d) { |w| destroy(q, w) }; finalize_domain(d); St { x: x, y: y } }\n","let St { x, y } = f(r, q, d); deallocate(a, erase_slot<N>(x)); deallocate(b, erase_slot<N>(y))"),
'slot1':("fn e2(r: ptr<N>, w: ref<exclusive_read, LifetimeDomain>) -> Storage { erase_slot<N>(destroy(r, w)) }\nfn f(%s) -> unit { let x = loan_exclusive_read(d) { |w| e2(r, w) }; let y = loan_exclusive_read(d) { |w| e2(q, w) }; finalize_domain(d); deallocate(a, x); deallocate(b, y) }\n"%A,"f(r, q, a, b, d)"),
'loop_list':("fn f(r: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain) -> unit { let n = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@next) }; match n { Some(q) => { "+both+" }, None => { "+e('r','a')+"finalize_domain(d); deallocate(b, erase_slot<N>(x)) }, } }\n","f(r, a, b, d)",SOME),
})
for n,v in P.items():
    open(n+'.nl','w').write(prog(*v))
    out=[]
    for b in sys.argv[1:]:
        r=subprocess.run([b,'--check',n+'.nl'],capture_output=True,text=True)
        c=subprocess.run([b,'--emit-c17-to',n+'.c',n+'.nl'],capture_output=True,text=True)
        out.append(('OK' if not r.returncode else ' '.join(r.stderr.split())[:230])+(' C:no' if c.returncode and not r.returncode else ''))
    print(n,*(['ALL '+out[0]] if len(set(out))==1 else out),sep='\n   ')
