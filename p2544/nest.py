import subprocess,sys,re
D='''sum Ans { Bare, With(HeapArray<u8>), }
fn drop(a: Ans) -> unit { match a { Bare => { unit }, With(k) => { release_heap(k) }, } }
'''
M='''fn main() -> unit { let h = match try_heap_array<u8>(usize(2)) { None => { return unit; }, Some(z) => { z }, }; drop(find(h, usize(4))) }
'''
E="fn main() -> unit { unit }\n"
def f(inner, after): return D+"fn find(h: HeapArray<u8>, n: usize) -> Ans { loop (i = usize(0)) { if (i < n) { loop (j = usize(0)) { "+inner+" }; "+after+" continue(i + usize(1)); } else { break unit; } }; Ans::With(h) }\n"
C={"inner no continue":f("if (i == usize(2)) { return Ans::With(h); } else { break unit; }",""),
"bad: inner leak":f("if (i == usize(2)) { return Ans::Bare; } else { break unit; }",""),
"bad: used after":f("if (i == usize(2)) { return Ans::With(h); } else { break unit; }","release_heap(h);"),
"bad: released before":f("if (i == usize(2)) { return Ans::With(h); } else { release_heap(h); break unit; }",""),
"inner continue":f("if (j < n) { if (i == usize(2)) { return Ans::With(h); } else { continue(j + usize(1)); } } else { break unit; }",""),
"owner loop variable":D+"fn find(h: HeapArray<u8>, n: usize) -> Ans { loop (i = usize(0), g = h) { if (i < n) { if (i == usize(2)) { return Ans::With(g); } else { continue(i + usize(1), g); } } else { break Ans::With(g); } } }\n"}
for k,s in C.items():
  for m in(M,E):
    open("t.nl","w").write(s+m);r=[]
    for cc in("m16","e2"):
      q=subprocess.run([f"../{cc}/newlangc","--check","t.nl"],capture_output=True,text=True); r.append(re.findall(r"\[([A-Z0-9-]+)\]",q.stderr) or "ok")
    print(k,*r)
