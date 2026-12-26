"""cost.py COMPILER: check time against the number of owner sums side by side,
and of facts that have nothing to do with them."""
import subprocess, sys, time
H="HeapArray<u8>"
PRE=f"""sum Ans {{ Bare, With({H}), }}
fn send(a: {H}, ok: bool) -> Ans {{ if (ok) {{ release_heap(a); Ans::Bare }} else {{ Ans::With(a) }} }}
fn opt(a: {H}, ok: bool) -> Option<{H}> {{ if (ok) {{ release_heap(a); Option<{H}>::None }} else {{ Option<{H}>::Some(a) }} }}
"""
def prog(n, facts, kind, shape):
    b=[]; undo=""
    for i in range(n):
        b.append(f"let a{i} = match try_heap_array<u8>(n) {{ None => {{ {undo}return unit; }}, Some(g) => {{ g }}, }};"); undo=f"release_heap(a{i}); "+undo
    for i in range(facts): b.append(f"let u{i} = if (n < usize({i+9})) {{ n + usize({i}) }} else {{ usize({i}) }};")
    E,F=("Bare","With") if kind=="sum" else ("None","Some"); f="send" if kind=="sum" else "opt"
    if shape=="calls": b+= [f"let r{i} = {f}(a{i}, c);" for i in range(n)]
    else: 
        t="Ans" if kind=="sum" else f"Option<{H}>"
        b+= [f"let r{i} = if (c) {{ release_heap(a{i}); {t}::{E} }} else {{ {t}::{F}(a{i}) }};" for i in range(n)]
    b+= [f"match r{i} {{ {E} => {{ unit }}, {F}(k) => {{ release_heap(k) }}, }};" for i in range(n)]
    return (PRE if kind=="sum" else "\n".join(PRE.split("\n")[2:]))+"fn f(n: usize, c: bool) -> unit {\n"+"\n".join(b)+"\nunit }\nfn main() -> unit { f(usize(3), true); f(usize(4), false) }\n"
for cc in sys.argv[1:]:
    for kind in ("option","sum"):
        for shape in ("calls","ifs"):
            for facts in (0,8,24):
                row=[]
                for n in (1,2,4,8):
                    open("c.nl","w").write(prog(n,facts,kind,shape)); t=time.time(); r=subprocess.run([cc,"--check","c.nl"],capture_output=True,text=True); row.append(f"{time.time()-t:.3f}{'' if not r.returncode else ' '+r.stderr.split('[')[1].split(']')[0]}")
                print(cc.split('/')[-2],kind,shape,"facts",facts,*row,flush=True)
