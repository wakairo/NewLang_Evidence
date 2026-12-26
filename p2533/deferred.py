"""deferred.py COMPILER...: positions that section 26.26a leaves out, and other odd places."""
import subprocess, sys, re, itertools
from pathlib import Path
H="HeapArray<u8>"; O=Path("def"); O.mkdir(exist_ok=True)
PACK=f"struct Pack {{ data: {H}, used: usize }}\nfn free_pack(p: Pack) -> unit {{ let Pack {{ data, used }} = p; release_heap(data) }}\nfn wrap(a: {H}) -> Pack {{ Pack {{ data: a, used: usize(1) }} }}\n"
def kinds():
    for pay in ("array","pack"):
        T,free,mk = (H,"release_heap","{}") if pay=="array" else ("Pack","free_pack","wrap({})")
        for con in ("option","sum"):
            S,N,F,d = (f"Option<{T}>","None","Some","") if con=="option" else ("Ans","Bare","With",f"sum Ans {{ Bare, With({T}), }}\n")
            yield pay+"-"+con, PACK+d+f"fn end(o: {S}) -> unit {{ match o {{ {N} => {{ unit }}, {F}(k) => {{ {free}(k) }}, }} }}\n", T,free,mk,S,N,F
take=lambda n,u="":f"let {n} = match try_heap_array<u8>(usize(3)) {{ None => {{ {u}return unit; }}, Some(got) => {{ got }}, }};"
def cases(T,free,mk,S,N,F):
    some=lambda x:f"{S}::{F}({mk.format(x)})"
    none=f"{S}::{N}"
    L=lambda b:f"fn go() -> unit {{ {take('a')} let o = {some('a')}; {b} }}\n"
    yield "borrow-idle", L("loan_read(o) { |r| unit }; end(o)")
    yield "borrow-write-idle", L("loan_write(o) { |r| unit }; end(o)")
    yield "borrow-excl", L("loan_exclusive_read(o) { |r| unit }; end(o)")
    yield "borrowed-match", L(f"loan_read(o) {{ |r| match r {{ {N} => {{ unit }}, {F}(k) => {{ unit }}, }} }}; end(o)")
    yield "borrowed-match-wild", L(f"loan_read(o) {{ |r| match r {{ {N} => {{ unit }}, {F}(_) => {{ unit }}, }} }}; end(o)")
    yield "borrowed-match-write", L(f"loan_write(o) {{ |r| match r {{ {N} => {{ unit }}, {F}(k) => {{ unit }}, }} }}; end(o)")
    yield "replace", L(f"let p = loan_write(o) {{ |r| replace(r, {none}) }}; end(p); end(o)")
    yield "store", L(f"loan_write(o) {{ |r| store(r, {none}) }}; end(o)")
    yield "swap", L(f"let p = {none}; loan_write(o) {{ |r| loan_write(p) {{ |q| swap(r, q) }} }}; end(p); end(o)")
    yield "read", L("let p = loan_read(o) { |r| read(r) }; end(p); end(o)")
    yield "ref-formal", f"fn f(r: ref<read,{S}>) -> unit {{ unit }}\n"+L("loan_read(o) { |r| f(r) }; end(o)")
    yield "field", f"struct Out {{ s: {S} }}\n"
    yield "loop-param", L("let p = loop (x = o) { break x; }; end(p)")
    yield "loop-break", f"fn go() -> unit {{ {take('a')} let p = loop (i = usize(0)) {{ break {some('a')}; }}; end(p) }}\n"
    yield "loop-return", f"fn mk(a: {H}) -> {S} {{ loop (i = usize(0)) {{ if (i < usize(3)) {{ continue(i + usize(1)); }} else {{ return {some('a')}; }} }} }}\nfn go() -> unit {{ {take('a')} end(mk(a)) }}\n"
    yield "array", f"fn f(x: Array<{S},1>) -> unit {{ unit }}\n"
    yield "option-of", f"fn f(x: Option<{S}>) -> unit {{ unit }}\n"
    yield "sum-of", f"sum Big {{ A, B({S}), }}\nfn f(x: Big) -> unit {{ unit }}\n"
    yield "result-ok", f"fn f(x: Result<{T},u8>) -> unit {{ unit }}\n"
    yield "result-err", f"fn f(x: Result<u8,{T}>) -> unit {{ unit }}\n"
    yield "ptr", f"fn f(x: ptr<{S}>) -> unit {{ unit }}\n"
    yield "generic", f"struct Oct<Q> {{ m: u8, v: Q }}\nfn f(x: Oct<{S}>) -> unit {{ unit }}\n"
    yield "heap-elem", f"fn f(x: HeapArray<{S}>) -> unit {{ unit }}\n"
    yield "alloc-one", f"fn go() -> unit {{ match try_allocate_one<{S}>() {{ None => {{ unit }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw); }}, }} }}\n"
    yield "export", f"export(c) fn f(x: {S}) -> unit {{ end(x) }}\n"
    yield "ptr-from", L("let p = loan_read(o) { |r| ptr_from_ref(r) }; end(o)")
    yield "discard-expr", f"fn go() -> unit {{ {take('a')} {some('a')}; unit }}\n"
    yield "none-kept", f"fn go() -> unit {{ let o = {none}; unit }}\n"
    yield "ok-none-end", f"fn go() -> unit {{ let o = {none}; end(o) }}\n"
    yield "ok-arg-ctor", f"fn go() -> unit {{ {take('a')} end({some('a')}) }}\n"
    yield "ok-block", L("let p = { let q = o; q }; end(p)")
    yield "ok-match-result", L(f"let p = match o {{ {N} => {{ {none} }}, {F}(k) => {{ {S}::{F}(k) }}, }}; end(p)")
    yield "assert-false", L("assert(false); end(o)")
if __name__=="__main__":
    res={}
    for k,pre,*a in kinds():
        for n,body in cases(*a):
            for m in ("live","dead"):
                call = "go()" if m=="live" and "fn go" in body else "unit"
                p=O/f"{k}-{n}-{m}.nl"; p.write_text(pre+body+f"fn main() -> unit {{ {call} }}\n")
                for i,cc in enumerate(sys.argv[1:]):
                    out=[]
                    for mode in (["--check"],[]):
                        r=subprocess.run([cc,*mode,str(p)],capture_output=True,text=True)
                        x=re.search(r"\[([A-Z0-9-]+)\]",r.stderr); out.append("ok" if not r.returncode else x.group(1) if x else f"rc{r.returncode}")
                    res.setdefault(n,{})[(i,k,m)]=out[0] if out[0]==out[1] else "/".join(out)
    for n,d in res.items():
        for i in range(len(sys.argv)-1):
            g={}
            for (j,k,m),v in d.items():
                if j==i: g.setdefault(v,[]).append(k+("" if m=="live" else "*"))
            print(n,i,"; ".join(f"{v}: {'ALL' if len(l)==8 else ' '.join(l)}" for v,l in g.items()))
