import subprocess,itertools,re,sys,collections
from forms import *
TG={"field":("w: ref<write,P>","store(w@a, usize(%d));"),"scalar":("w: ref<write,usize>","store(w, usize(%d));"),
"payload":("w: ref<write,Option<usize>>","match w { Some(k) => { store(k, usize(%d)) }, None => { unit }, };"),
"payfield":("w: ref<write,Option<P>>","match w { Some(k) => { store(k@a, usize(%d)) }, None => { unit }, };"),
"numpay":("w: ref<write,Num>","match w { At(k) => { store(k, usize(%d)) }, Missing => { unit }, };"),
"whole":("w: ref<write,Option<usize>>","store(w, Option<usize>::Some(usize(%d)));")}
RR={k:v for k,v in RES.items()}
R=collections.defaultdict(dict)
for res,t in itertools.product(RR,TG):
  ty,f,m,_=RES[res]; own=res in OWN; fo,wr=TG[t]; h=f"h: {H}, " if own else ""; fr="release_heap(h); " if own and res!="heap" else ""
  for w in itertools.product((0,1),repeat=3):
    if not any(w): continue
    a,b,c=[wr%v if x else "" for x,v in zip(w,(1,2,3))]
    A,B,C=(a,f),(b+fr,m),(c+fr,m)
    ret=lambda p:f"{p[0]} return {p[1]};"
    val=lambda p:f"{p[0]} {p[1]}"
    S={"nested-ret":f"if (n > usize(3)) {{ {ret(A)} }} else {{ if (n > usize(1)) {{ {ret(B)} }} else {{ {ret(C)} }} }}",
       "nested-val":f"if (n > usize(3)) {{ {val(A)} }} else {{ if (n > usize(1)) {{ {val(B)} }} else {{ {val(C)} }} }}",
       "early":f"if (n > usize(3)) {{ {ret(A)} }} else {{ unit }}; if (n > usize(1)) {{ {ret(B)} }} else {{ unit }}; {val(C)}",
       "early-ret":f"if (n > usize(3)) {{ {ret(A)} }} else {{ unit }}; if (n > usize(1)) {{ {ret(B)} }} else {{ {ret(C)} }}",
       "nested-then":f"if (n > usize(1)) {{ if (n > usize(3)) {{ {ret(A)} }} else {{ {ret(B)} }} }} else {{ {ret(C)} }}",
       "two-ret":f"if (n > usize(3)) {{ {ret(A)} }} else {{ {ret(C)} }}","two-val":f"if (n > usize(3)) {{ {val(A)} }} else {{ {val(C)} }}"}
    for s,x in S.items():
      open("n.nl","w").write(DECL+f"fn find({fo}, {h}n: usize) -> {ty} {{ {x} }}\nfn main() -> unit {{ unit }}\n")
      for cc in sys.argv[1:]:
        q=subprocess.run([f"../{cc}/newlangc","--check","n.nl"],capture_output=True,text=True); z=re.search(r"\[([A-Z0-9-]+)\]",q.stderr); R[cc][res,t,s,w]="ok" if not q.returncode else z.group(1)
for cc,d in R.items():
  print(cc,collections.Counter(d.values())); g=collections.defaultdict(collections.Counter)
  for (r,t,s,w),v in d.items():
    if v!="ok": g[t,s,v][r]+=1
  for k,v in sorted(g.items()): print("  ",*k,dict(v))
  sp=collections.Counter()
  for (r,t,s,w) in d:
    if s=="nested-ret": sp[len({d[r,t,x,w] =="ok" for x in ("nested-ret","nested-val","early","early-ret","nested-then")})]+=1
  print("   split",dict(sp))
