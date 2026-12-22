import subprocess
from concurrent.futures import ThreadPoolExecutor
S="struct P { a: i8, b: i8 }\nsum U { A, B(i8) }\nsum W { L, R(P) }\nsum E { X, Y }\n"
# name: extra decls, params, body(danger), safe call
AL="match try_allocate_one<i8>() { None => { %s }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<i8>(raw); let life = lifetime_domain(); let c = loan_read(life) { |q| initialize(s, x, q) }; let o = loan_read(life) { |q| read(ref_from_ptr(read, c, q)) }; let t = loan_exclusive_read(life) { |z| destroy(c, z) }; let k = erase_slot<i8>(t); finalize_domain(life); deallocate(allocation, k); %s }, }"
F={
'scalar-div':("x: i8, d: i8","i8(9) / d","f(i8(3), i8(3))"),
'minmax':("x: i8, d: i8","if (d == i8(0)) { i8(0) } else { x / d }","f(i8(3), i8(3))"),
'join':("x: i8, c: bool","let d = if (c) { x } else { i8(3) }; i8(9) / d","f(i8(3), true)"),
'join-dead':("x: i8, c: bool","let d = if (c) { i8(0) } else { i8(3) }; i8(9) / d","f(i8(3), false)"),
'early':("x: i8, c: bool","if (c) { return i8(1); } else { unit }; let r = i8(9) / x; r","f(i8(0), true)"),
'neverarm':("x: i8, c: bool","if (c) { i8(9) / x } else { i8(1) }","f(i8(0), false)"),
'struct':("p: P, x: i8","i8(9) / p@a","f(P { a: i8(3), b: i8(0) }, i8(1))"),
'struct-local':("x: i8","let p = P { a: x, b: x }; let q = p; let d = q@a; i8(9) / d","f(i8(3))"),
'sum':("u: U, x: i8","match u { A => { i8(1) }, B(v) => { i8(9) / v } }","f(U::B(i8(3)), i8(1))"),
'sum-dead':("u: U, x: i8","match u { A => { i8(1) }, B(v) => { i8(9) / v } }","f(U::A, i8(1))"),
'sum-dead2':("e: E, x: i8","match e { X => { i8(1) }, Y => { i8(9) / x } }","f(E::X, i8(0))"),
'sum-local':("x: i8, c: bool","let u = if (c) { U::B(x) } else { U::A }; match u { A => { i8(1) }, B(v) => { i8(9) / v } }","f(i8(0), false)"),
'sumstruct':("w: W, x: i8","match w { L => { i8(1) }, R(p) => { let d = p@a; i8(9) / d } }","f(W::L, i8(1))"),
'ret':("x: i8","let d = g(x); i8(9) / d","f(i8(3))"),
'loop':("x: i8, k: usize","loop (i = usize(0)) { if (i < k) { let d = i8(9) / x; continue(i + usize(1)); } else { break x; } }","f(i8(0), usize(0))"),
'loop2':("x: i8, k: usize","let d = loop (i = usize(0), w = i8(3)) { if (i < k) { continue(i + usize(1), x); } else { break w; } }; i8(9) / d","f(i8(0), usize(0))"),
'write':("x: i8, c: bool","let d = i8(3); if (c) { loan_write(d) { |r| store(r, x) } } else { unit }; i8(9) / d","f(i8(0), false)"),
'and':("x: i8, c: bool","let b = c && i8(9) / x == i8(3); if (b) { i8(1) } else { i8(2) }","f(i8(0), false)"),
'nested':("x: i8, c: bool","let d = if (c) { i8(9) / x } else { i8(3) }; d","h(i8(0))"),
'refread':("r: ref<read,i8>, x: i8","let d = read(r); i8(9) / d","loan_read(q) { |r| f(r, i8(1)) }"),
'refwrite':("r: ref<write,i8>, x: i8, c: bool","if (c) { store(r, i8(9) / x) } else { unit }; i8(1)","loan_write(q) { |r| f(r, i8(0), false) }"),
'refsum':("r: ref<read,U>, x: i8","match r { A => { i8(1) }, B(v) => { let d = read(v); i8(9) / d } }","loan_read(u) { |r| f(r, i8(1)) }"),
'refsum-dead':("r: ref<read,U>, x: i8","match r { A => { i8(1) }, B(v) => { i8(9) / x } }","loan_read(u) { |r| f(r, i8(0)) }"),
'ptr':("p: ptr<i8>, x: i8, c: bool","if (c) { i8(9) / x } else { i8(1) }",None),
'conv':("x: usize, c: bool","let v = if (c) { x } else { usize(3) }; let y = u8(v); i8(1)","f(usize(300), false)"),
'add-usize':("x: usize, c: bool","let v = if (c) { x } else { usize(3) }; let y = v + usize(1); i8(1)","f(usize(18446744073709551615), false)"),
'mul':("x: i8, c: bool","let v = if (c) { x } else { i8(3) }; v * i8(2)","f(i8(100), false)"),
'elem':("x: usize, c: bool","let a = Array<i8,4>{i8(1),i8(2),i8(3),i8(4)}; let v = if (c) { x } else { usize(3) }; loan_read(a) { |r| read(element(array_span(r), v)) }","f(usize(9), false)"),
'heap-none':("x: i8",AL%("i8(9) / x","o"),"f(i8(3))"),
'heap-some':("x: i8",AL%("i8(1)","i8(9) / o"),"f(i8(3))"),
'heap-dead':("x: i8, c: bool","if (c) { "+AL%("i8(1)","i8(9) / x")+" } else { i8(1) }","f(i8(0), false)"),
'heap-after':("x: i8","let y = "+AL%("i8(1)","o")+"; i8(9) / y","f(i8(3))"),
}
def run(a):
    b,n,k=a; p,body,call=F[n]
    t=S+"fn g(x: i8) -> i8 { x }\n"+f"fn f({p}) -> i8 {{ {body} }}\nfn h(x: i8) -> i8 {{ "+("f(x, false)" if n=='nested' else "x")+" }\n"
    if k=='uncalled' or call is None: m=""
    else: m="let q = i8(3); let u = U::A; let z = "+call+"; "
    if k=='viafn': t+="fn w() -> i8 { "+m+"z }\n"; m=""
    if k=='twice': m+=m.split('; let z')[1].join(["let z2",""])[:-1] if False else ("let z2 = "+call+"; " if call else "")
    f=f'/tmp/df/{b}-{n}-{k}.nl'; open(f,'w').write(t+f"fn main() -> unit {{ {m}unit }}\n")
    q=subprocess.run([f'/tmp/{b}/newlangc','--check',f],capture_output=True,text=True); e=q.stderr
    return n,k,b,'ACCEPT' if q.returncode==0 else e[e.find('error('):e.find(']')+1]
R=list(ThreadPoolExecutor(4).map(run,[(b,n,k) for n in F for k in('uncalled','called','viafn','twice') if not(k!='uncalled' and F[n][2] is None) for b in('b','nb')]))
D={}
for n,k,b,r in R: D.setdefault(n,{})[k,b]=r
for n in D: print(n.ljust(12),' | '.join(f"{k}: {D[n][k,'nb']}"+('' if D[n][k,'nb']==D[n][k,'b'] else f"  (main {D[n][k,'b']})") for k in('uncalled','called','viafn','twice') if (k,'nb') in D[n]))
