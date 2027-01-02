import subprocess,itertools,sys,collections
from concurrent.futures import ThreadPoolExecutor
T="""struct N { k: u8, next: Option<ptr<N>> }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain }
struct Two { r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain }
struct Half { r: ptr<N>, a: Allocation }
struct Left { a: Allocation, s: Storage, d: LifetimeDomain }
struct Ld { a: Allocation, d: LifetimeDomain }
sum MOwn { No, Yes(Own), }
sum MTwo { Non, Both(Two), }
"""
def init(raw,v,out,nx="Option<ptr<N>>::None"): return "let s_%s = into_slot<N>(%s); let %s = loan_read(d) { |t| initialize(s_%s, N { k: u8(%d), next: %s }, t) }; "%(out,raw,out,out,v,nx)
def e(r,a,x): return "let %s = loan_exclusive_read(d) { |w| destroy(%s, w) }; deallocate(%s, erase_slot<N>(%s)); "%(x,r,a,x)
OG="let OneBacking { allocation: a, raw: ra } = g; "; OH="let OneBacking { allocation: b, raw: rb } = h; "
def makers(nx):
    return {
 'mk_inline':("",OG+OH+"let d = lifetime_domain(); "+init('rb',2,'q')+init('ra',1,'r',nx)),
 'mk_two':("fn mk(g: OneBacking, h: OneBacking) -> Two { "+OG+OH+"let d = lifetime_domain(); "+init('rb',2,'q')+init('ra',1,'r',nx)+"Two { r: r, q: q, a: a, b: b, d: d } }\n","let Two { r, q, a, b, d } = mk(g, h); "),
 'mk_add':("fn one(h: OneBacking) -> Own { "+OH+"let d = lifetime_domain(); "+init('rb',2,'q')+"Own { r: q, a: b, d: d } }\nfn add(o: Own, g: OneBacking) -> Two { let Own { r: q, a: b, d } = o; "+OG+init('ra',1,'r',nx)+"Two { r: r, q: q, a: a, b: b, d: d } }\n","let Two { r, q, a, b, d } = add(one(h), g); "),
 'mk_add2':("fn one(h: OneBacking) -> Own { "+OH+"let d = lifetime_domain(); "+init('rb',2,'q')+"Own { r: q, a: b, d: d } }\nstruct Nw { r: ptr<N>, a: Allocation, d: LifetimeDomain }\nfn add(d: LifetimeDomain, g: OneBacking) -> Nw { "+OG+init('ra',1,'r')+"Nw { r: r, a: a, d: d } }\n","let Own { r: q, a: b, d: d0 } = one(h); let Nw { r, a, d } = add(d0, g); "),
    }
AR="r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain"
ends={
 'inline':("",e('r','a','x')+e('q','b','y')+"finalize_domain(d)"),
 'end2':("fn en(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain { "+e('r','a','x')+"d }\n","let d1 = en(r, a, d); let d2 = en(q, b, d1); finalize_domain(d2)"),
 'end1':("fn en(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain { "+e('r','a','x')+"d }\n","let d = en(r, a, d); ".replace("let d =","let d5 =")+e('q','b','y').replace('(d)','(d5)')+"finalize_domain(d5)"),
 'all':("fn al("+AR+") -> unit { "+e('r','a','x')+e('q','b','y')+"finalize_domain(d) }\n","al(r, q, a, b, d)"),
 'allrev':("fn al("+AR+") -> unit { "+e('q','b','y')+e('r','a','x')+"finalize_domain(d) }\n","al(r, q, a, b, d)"),
 'two':("fn al(t: Two) -> unit { let Two { r, q, a, b, d } = t; "+e('r','a','x')+e('q','b','y')+"finalize_domain(d) }\n","al(Two { r: r, q: q, a: a, b: b, d: d })"),
 'ownhalf':("fn al(o: Own, p: Half) -> unit { let Own { r, a, d } = o; let Half { r: q, a: b } = p; "+e('r','a','x')+e('q','b','y')+"finalize_domain(d) }\n","al(Own { r: r, a: a, d: d }, Half { r: q, a: b })"),
 'last':("fn cl(o: Own) -> unit { let Own { r, a, d } = o; "+e('r','a','x')+"finalize_domain(d) }\n",e('r','a','x')+"cl(Own { r: q, a: b, d: d })"),
 'split2':("fn cl(o: Own) -> unit { let Own { r, a, d } = o; "+e('r','a','x')+"finalize_domain(d) }\nfn fi(h: Half, o: Own) -> unit { let Own { r: q, a: b, d } = o; let Half { r, a } = h; "+e('r','a','x')+"cl(Own { r: q, a: b, d: d }) }\n","fi(Half { r: r, a: a }, Own { r: q, a: b, d: d })"),
 'split3':("fn en(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain { "+e('r','a','x')+"d }\nfn cl(r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain) -> unit { let d1 = en(r, a, d); let d2 = en(q, b, d1); finalize_domain(d2) }\n","cl(r, q, a, b, d)"),
 'fin':("fn fn1(d: LifetimeDomain) -> unit { finalize_domain(d) }\n",e('r','a','x')+e('q','b','y')+"fn1(d)"),
 'fin_all':("fn fn1(d: LifetimeDomain) -> unit { finalize_domain(d) }\nfn al("+AR+") -> unit { "+e('r','a','x')+e('q','b','y')+"fn1(d) }\n","al(r, q, a, b, d)"),
 'left':("fn en(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> Left { let x = loan_exclusive_read(d) { |w| destroy(r, w) }; Left { a: a, s: erase_slot<N>(x), d: d } }\n","let Left { a: a1, s: s1, d: d1 } = en(r, a, d); let Left { a: a2, s: s2, d: d2 } = en(q, b, d1); finalize_domain(d2); deallocate(a1, s1); deallocate(a2, s2)"),
 'msum':("fn al(m: MTwo) -> unit { match m { Non => { unit }, Both(t) => { let Two { r, q, a, b, d } = t; "+e('r','a','x')+e('q','b','y')+"finalize_domain(d) }, } }\n","al(MTwo::Both(Two { r: r, q: q, a: a, b: b, d: d }))"),
}
us={ 'none':("",""),
 'read2':("","let v = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); match read(w@next) { None => { u8(0) }, Some(z) => { let y = ref_from_ptr(read, z, t); read(y@k) }, } }; "),
 'usefn':("fn us(r: ptr<N>, t: ref<read, LifetimeDomain>) -> u8 { let w = ref_from_ptr(read, r, t); match read(w@next) { None => { u8(0) }, Some(z) => { let y = ref_from_ptr(read, z, t); read(y@k) }, } }\n","let v = loan_read(d) { |t| us(r, t) }; "),
 'link':("fn li(r: ptr<N>, q: ptr<N>, t: ref<read, LifetimeDomain>) -> unit { let w = ref_from_ptr(write, r, t); store(w@next, Option<ptr<N>>::Some(q)) }\n","loan_read(d) { |t| li(r, q, t) }; "),
 'thru':("struct Dr { r: ptr<N>, d: LifetimeDomain }\nfn us(r: ptr<N>, d: LifetimeDomain) -> Dr { let v = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); match read(w@next) { None => { u8(0) }, Some(z) => { let y = ref_from_ptr(read, z, t); read(y@k) }, } }; Dr { r: r, d: d } }\n","let Dr { r: r9, d: d9 } = us(r, d); let r = r9; let d = d9; ".replace("let r = r9; let d = d9; ","")),
}
main=lambda m,u,en: "fn work(g: OneBacking, h: OneBacking) -> unit { "+m+u+en+" }\nfn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(g) => { match try_allocate_one<N>() { None => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, Some(h) => { work(g, h) }, } }, } }\n"
P={}
for nxn,nx in (('N',"Option<ptr<N>>::None"),('S',"Option<ptr<N>>::Some(q)")):
  for (mk,(mf,mb)),(un,(uf,ub)),(en,(ef,eb)) in itertools.product(makers(nx).items(),us.items(),ends.items()):
    eb2=eb
    if un=='thru':
        import re
        eb2=re.sub(r"\br\b(?=[,)])","r9",re.sub(r"\bd\b(?=[,)])","d9",re.sub(r"(\b[rd]): (r|d)\b",lambda m:m.group(0)+('9'),eb)))
        eb2=eb2.replace("r99","r9").replace("d99","d9")
    P['-'.join((nxn,mk,un,en))]=T+mf+uf+ef+main(mb,ub,eb2)
def one(x):
    n,t=x; f='/tmp/rootsWzqA/m_'+n+'.nl'; open(f,'w').write(t); r=[]
    for b in sys.argv[1:]:
        q=subprocess.run([b,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',q.stderr); r.append(m.group(1)+' '+m.group(2)[:60] if q.returncode else 'ok')
    return n,r
import re
with ThreadPoolExecutor(4) as E: R=list(E.map(one,P.items()))
for k in range(len(sys.argv)-1):
    c=collections.defaultdict(list)
    for n,r in R: c[r[k]].append(n)
    print('==',sys.argv[1+k],len(R))
    for a,b in sorted(c.items(),key=lambda z:-len(z[1])): print(len(b),a,b[:7])
