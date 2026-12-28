"""Conditional writes to a matched payload between a check and its use (#2557).
usage: joinfuzz.py NEWLANGC SEED COUNT
A use is called bad if any write since the check can touch the place. Arms that exclude each other can make such a
program right, so what is accepted runs with 56 pairs of numbers under ASan."""
import random,subprocess,sys,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
K,S,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
LIB="""struct R { a: usize, b: usize }
struct Q { w: usize, r: R }
struct P { x: usize, q: Q, y: usize }
sum I { No, Yes(P) }
sum S { E, A(P), B(I), C(Q) }
fn put(r: ref<write,usize>, n: usize) -> unit { store(r, n) }
fn may(r: ref<write,usize>, n: usize) -> unit { if (n > usize(5)) { store(r, n) } else { unit } }
fn low(r: ref<write,R>, n: usize) -> unit { if (n > usize(5)) { store(r@a, n) } else { unit } }
"""
LEAF={"p@x":"x","p@y":"y","g@w":"q.w","h@a":"q.r.a","h@b":"q.r.b"}
WHOLE={"g":("q.","Q { w: n, r: R { a: n, b: n } }"),"h":("q.r.","R { a: n, b: n }"),"p":("","P { x: n, q: Q { w: n, r: R { a: n, b: n } }, y: n }")}
def ops(r,d,hit):
    """One statement that is unit."""
    k=r.random()
    if d and k<.6:
        c=r.choice(["n > usize(3)","m < n","read(p@y) < n","n == usize(2)"])
        a=ops(r,d-1,hit); b=ops(r,d-1,hit) if r.random()<.4 else "unit"
        return f"if ({c}) {{ {a} }} else {{ {b} }}" if r.random()<.6 else f"if ({c}) {{ {b} }} else {{ {a} }}"
    if d and k<.68:
        a=ops(r,d-1,hit); b=ops(r,d-1,hit)
        return f"{a}; {b}"
    if k<.9:
        l=r.choice(list(LEAF)); hit.add(LEAF[l])
        return r.choice([f"store({l}, n)",f"put({l}, n)",f"may({l}, n)",f"let z{r.randrange(10**6)} = replace({l}, m); unit"])
    if k<.94:
        hit.add("q.r.a"); return "low(h, n)"
    w=r.choice(list(WHOLE)); hit.update(v for v in LEAF.values() if v.startswith(WHOLE[w][0]))
    return f"store({w}, {WHOLE[w][1]})"
def gen(seed):
    r=random.Random(seed); hit=set(); bad=False
    u=r.choice(list(LEAF)); body="".join(f"{ops(r,3,hit)}; " for _ in range(r.randint(1,3)))
    bad=LEAF[u] in hit
    use=f"if (read({u}) < len(s)) {{ {body}read(element(s, read({u}))) }} else {{ u8(9) }}"
    k=r.random()
    if k<.2:
        # the known sum itself is read after the match
        j=r.choice(["x","y"]); hit=set(); body="".join(f"{ops(r,3,hit)}; " for _ in range(r.randint(1,2))); bad=j in hit
        t=f"""fn f(s: span<read,u8>, n: usize, m: usize) -> u8 {{ if (usize(1) < len(s)) {{ let o = S::A(P {{ x: usize(1), q: Q {{ w: n, r: R {{ a: m, b: n }} }}, y: usize(1) }}); loan_write(o) {{ |r| match r {{ E => {{ unit }}, A(p) => {{ let g = p@q; let h = g@r; {body}unit }}, B(i) => {{ unit }}, C(g) => {{ unit }}, }} }}; match o {{ E => {{ u8(0) }}, A(p) => {{ read(element(s, p@{j})) }}, B(i) => {{ u8(0) }}, C(g) => {{ u8(0) }}, }} }} else {{ u8(0) }} }}"""
        call="f(s, a, b)"
    else:
        arm=f"let g = p@q; let h = g@r; {use}"
        A,B=("u8(0)",f"match i {{ No => {{ u8(0) }}, Yes(p) => {{ {arm} }}, }}") if k<.5 else (arm,"u8(0)")
        t=f"fn f(r: ref<write,S>, s: span<read,u8>, n: usize, m: usize) -> u8 {{ match r {{ E => {{ u8(0) }}, A(p) => {{ {A} }}, B(i) => {{ {B} }}, C(g) => {{ u8(0) }}, }} }}"
        P="P { x: usize(1), q: Q { w: usize(0), r: R { a: usize(2), b: usize(1) } }, y: usize(1) }"
        o=f"S::B(I::Yes({P}))" if k<.5 else f"S::A({P})"
        call=f"{{ let o = {o}; loan_write(o) {{ |r| f(r, s, a, b) }} }}"
    main=f"""fn go(s: span<read,u8>, a: usize, b: usize) -> u8 {{ {call} }}
fn main() -> unit {{ let v = Array<u8,3>{{u8(1), u8(2), u8(3)}}; loan_read(v) {{ |q| let s = array_span(q); """+" ".join(f"let c{i}{j} = go(s, usize({i}), usize({j}));" for i in (0,1,2,3,4,5,6,9) for j in (0,1,2,3,4,6,10))+" unit }; unit }\n"
    return LIB+t+"\n"+main,bad
def one(seed):
    t,bad=gen(seed)
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); f=d/"a.nl"; f.write_text(t); q=subprocess.run([K,f],capture_output=True,text=True)
        if q.returncode: 
            c=q.stderr[q.stderr.find("["):q.stderr.find("]")+1]; return seed,("bad" if bad else "good")+" refused "+c,t
        (d/"a.c").write_text(q.stdout)
        q=subprocess.run(["gcc-14","-std=c17","-w","-O1","-fsanitize=address,undefined","-fno-sanitize-recover=all",d/"a.c","-o",d/"a"],capture_output=True,text=True)
        if q.returncode: return seed,"!! C "+q.stderr[:100],t
        q=subprocess.run([d/"a"],capture_output=True,text=True)
        return seed,"!! RUN" if q.returncode else "good accepted" if not bad else "?? can touch, but never does in 56 runs",t
C=collections.Counter(); shown=0
with ThreadPoolExecutor(4) as e:
    for s,o,t in e.map(one,range(S,S+N)):
        C[o]+=1
        if o[0] in "!?" and shown<3: shown+=1; print(s,o); print(t)
for k,v in C.most_common(): print(v,k)
