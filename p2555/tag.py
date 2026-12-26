"""Writes that change the variant itself; the caller uses what it finds as an index."""
import subprocess,itertools,sys,re,collections
cc=sys.argv[1]; C=collections.Counter(); bad=[]; S=collections.Counter()
W={"keep":("",3),"some3":("store(w, Option<usize>::Some(usize(3)));",3),"some9":("store(w, Option<usize>::Some(usize(9)));",9),"none":("store(w, Option<usize>::None);",None)}
for a,b,c in itertools.product(W,repeat=3):
 for form in ("ret","val","early"):
  for nv,where in ((9,"span"),(1,"span"),(9,"unwrap")):
   r="return n;" if form!="val" else "n"
   x=f"if (n > usize(3)) {{ {W[a][0]} {r} }} else {{ if (n > usize(1)) {{ {W[b][0]} {r} }} else {{ {W[c][0]} {r} }} }}" if form!="early" else f"if (n > usize(3)) {{ {W[a][0]} return n; }} else {{ unit }}; if (n > usize(1)) {{ {W[b][0]} return n; }} else {{ {W[c][0]} return n; }}"
   src=f"fn find(w: ref<write,Option<usize>>, n: usize) -> usize {{ {x} }}\nfn go(s: span<read,u8>, n: usize) -> unit {{ if (len(s) < usize(5)) {{ return unit; }} else {{ unit }}; let c = Option<usize>::Some(usize(3)); let r = loan_write(c) {{ |w| find(w, n) }}; let q = match c {{ Some(k) => {{ k }}, None => {{ usize({nv}) }}, }}; let v = read(element(s, q)); unit }}\nfn main() -> unit {{ unit }}\n"
   if where=="unwrap": continue
   open("g.nl","w").write(src); q=subprocess.run([cc,"--check","g.nl"],capture_output=True,text=True)
   vals=[nv if W[z][1] is None else W[z][1] for z in (a,b,c)]; isbad=any(v>4 for v in vals)
   m=re.search(r"\[([A-Z0-9-]+)\]",q.stderr); C[isbad,"ok" if not q.returncode else m.group(1)]+=1
   if not isbad and q.returncode: S[a,b,c,form]+=1
   if isbad and not q.returncode: bad.append((a,b,c,form,nv))
print(S);print(C,"FALSE ACCEPT",bad[:5])
