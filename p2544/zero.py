"""Every Return leaves through a loop or an IF and writes through a parameter first."""
import subprocess,sys,re
H="HeapArray<u8>"
D=f"struct P {{ a: usize, b: usize }}\nsum Ans {{ Bare, With({H}), }}\nsum Num {{ At(usize), Missing, }}\nsum Flag {{ Yes, No, }}\n"
R={"int":("usize","i","usize(9)"),"flag":("Flag","Flag::Yes","Flag::No"),"num":("Num","Num::At(i)","Num::Missing"),"opt":("Option<usize>","Option<usize>::Some(i)","Option<usize>::None"),
"prod":("P","P { a: i, b: i }","P { a: n, b: n }"),
"heap":(H,"h","h"),"ans":("Ans","Ans::With(h)","Ans::Bare"),"oh":(f"Option<{H}>",f"Option<{H}>::Some(h)",f"Option<{H}>::None")}
W={"scalar":("w: ref<write,usize>","store(w, usize(4));"),"field":("w: ref<write,P>","store(w@a, usize(4));"),"span":("w: span<write,usize>","if (usize(1) < len(w)) { store(element(w, usize(1)), usize(4)) } else { unit };")}
def prog(t,w,place,shape):
    ty,f,e=R[t]; own=t in("heap","ans","oh"); wf,wr=W[w]; end="release_heap(h); " if t in("ans","oh") else ""
    a=wr if place in("hit","both") else ""; b=wr if place in("end","both") else ""
    p=f"fn find({wf}, {'h: '+H+', ' if own else ''}n: usize) -> {ty} "
    if shape=="ret": return D+p+f"{{ loop (i = usize(0)) {{ if (i < n) {{ if (i == usize(1)) {{ {a} return {f}; }} else {{ unit }}; continue(i + usize(1)); }} else {{ {b} {end}return {e}; }} }} }}\n"
    if shape=="brk": return D+p+f"{{ loop (i = usize(0)) {{ if (i < n) {{ if (i == usize(1)) {{ {a} return {f}; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break unit; }} }}; {b} {end}{e} }}\n"
    return D+p+f"{{ let i = n; if (i == usize(1)) {{ {a} return {f}; }} else {{ {b} {end}return {e}; }} }}\n"
C=[(t,w,p,s) for t in R for w in W for p in("hit","end","both") for s in("ret","brk","if")]
if __name__=="__main__":
  for c in C:
    open("t.nl","w").write(prog(*c)+"fn main() -> unit { unit }\n"); o=[]
    for cc in sys.argv[1:]:
        q=subprocess.run([f"../{cc}/newlangc","--check","t.nl"],capture_output=True,text=True); o.append((re.findall(r"\[([A-Z0-9-]+)\]",q.stderr) or ["ok"])[0])
    if set(o)!={"ok"}: print(*c,*o)
  print(len(C))
