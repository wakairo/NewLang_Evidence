"""usage: edge.py OLD NEW: one more value at a time, around the place where the form changes"""
import subprocess,sys,collections,concurrent.futures as F
O,N=sys.argv[1:3]
LIB="""struct Out { pos: usize, bad: bool }
fn low(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) } }
fn three(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { put(d, q, v); put(d, q, v); put(d, q, v) }
fn pick(s: span<read,u8>, i: usize) -> Option<u8> { if (i < len(s)) { Option<u8>::Some(read(element(s, i))) } else { Option<u8>::None } }
"""
def pad(k): return "".join(f"let x{i} = v < u8({i%200+1}); " for i in range(k))
T={
 "relation":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8, a: usize) -> unit {{ {pad(k)} let i = low(a, len(d)); if (i {'<=' if w else '<'} len(d)) {{ store(element(d, i), v) }} else {{ unit }} }}",
 "bounded":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8, a: usize) -> unit {{ {pad(k)} if (usize(1) <= len(d)) {{ let i = low(a, len(d) - usize({0 if w else 1})); store(element(d, i), v) }} else {{ unit }} }}",
 "ref":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ {pad(k)} let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| three(d, q, v); three(d, q, v); let p = read(q@pos); {'store(element(d, p), v)' if w else 'if (p < len(d)) { store(element(d, p), v) } else { unit }'} }}; let Out {{ pos, bad }} = o; bad }}",
 "known":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8) -> unit {{ {pad(k)} let i = low(usize(3), usize(9)); if (usize({3 if w else 4}) <= len(d)) {{ store(element(d, i), v) }} else {{ unit }} }}",
 "option":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8, a: usize) -> unit {{ {pad(k)} let g = Array<u8,4>{{v, v, v, v}}; let r = loan_read(g) {{ |z| pick(array_span(z), a) }}; match r {{ Some(b) => {{ if (a < len(d)) {{ store(element(d, {'usize(b)' if w else 'a'}), b) }} else {{ unit }} }}, None => {{ unit }}, }} }}",
 "later":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8, a: usize) -> unit {{ let i = low(a, len(d)); {pad(k)} if (usize(1) <= len(d)) {{ let j = low(i, len(d) - usize(1)); store(element(d, {'i' if w else 'j'}), v) }} else {{ unit }} }}",
 "calls":lambda k,w:f"export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| {'put(d, q, v); '*(k+1)} let p = read(q@pos); {'store(element(d, p), v)' if w else 'if (p < len(d)) { store(element(d, p), v) } else { unit }'} }}; let Out {{ pos, bad }} = o; bad }}",
 "values":lambda k,w:"export(c) fn go(nonnull d: span<write,u8>, v: u8) -> usize { let t0 = usize(1); " + "".join(f"let t{i+1} = low(t{i}, usize({i+2})); " for i in range(k)) + f"if (usize({1 if w else 2}) <= len(d)) {{ store(element(d, t{k}), v); usize(0) }} else {{ usize(0) }} }}",
}
import tempfile,os
def run(x,s,*o):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s)
        r=subprocess.run([os.path.abspath(x),'--emit-c-library','o','a.nl'],cwd=d,capture_output=True,text=True)
        return r.returncode,r.stderr,open(d+'/o.c').read().split('\n',12)[-1] if r.returncode==0 else ''
def one(a):
    n,k,w=a; s=LIB+T[n](k,w)+"\nfn main() -> unit { unit }\n"
    x,y=run(O,s),run(N,s)
    return n,k,w,x,y
R=[*range(0,12)]+[int(v) for v in sys.argv[3:]]
if len(sys.argv)>4: R=[*range(int(sys.argv[3]),int(sys.argv[4]))]
c=collections.Counter(); 
with F.ThreadPoolExecutor(4) as p:
  for n,k,w,x,y in p.map(one,[(n,k,w) for n in (os.environ.get("ONLY") or ",".join(T)).split(",") for w in (0,1) for k in R]):
    same='same' if x[:2]==y[:2] else 'DIFF'
    c[n,w,x[0],y[0],same,'C='if x[2]==y[2] else 'C~']+=1
    if same=='DIFF' and c[n,w,'p']<2: c[n,w,'p']+=1; print(n,k,w,x[:2],y[:2],sep='\n  ')
for k in sorted(c,key=str): print(k,c[k])
