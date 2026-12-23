import sys,subprocess; sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2455'); sys.dont_write_bytecode=True
import forms as m
N=("node",0,"Node",0); D=("domain",0); E=[("free",N),("free",D)]
def g(n,some): return [("grant",n,[D],5,[],some)]
def u(e,o=None,body=()): return [("until","x < u8(3)",list(body),e,o or e)]
R,S=("raw",5,"u8"),("raw",6,"u8")
fr=[("free",R)]; both=[("free",R),("free",S)]
def two(some): return [("grant",R,[],1,[],[("grant",S,[],1,fr,some)])]
P={"if-both":g(N,[("if","x < u8(3)",u(E),u(E))]),"if-one":g(N,[("if","x < u8(3)",u(E),E)]),"if-other":g(N,[("if","x < u8(3)",E,u(E))]),
"raw-if-one":[("grant",R,[],1,[],[("if","x < u8(3)",u(fr),fr)])],"raw-match-one":[("grant",R,[],1,[],[("match",u(fr),fr)])],
"raw-none-until":[("domain",D),("grant",R,[],1,u([("free",D)]),[*fr,("free",D)])],
"two-order":two(u(both,both[::-1])),"two-none":[("grant",R,[],1,[],[("grant",S,[],1,u(fr),both)])],"two-seq":two(u(fr)+u([("free",S)])),
"until-exit":[("grant",R,[],1,[],[*u(fr),("exit","x < u8(3)","return",[])])],
"until-grant-after":[("grant",R,[],1,[],u(fr))]+[("grant",S,[],1,[],[("free",S)])],
"write-until":g(N,u(E,None,[("write",N,3)])),"write-until-if":g(N,[("if","x < u8(3)",u(E,None,[("write",N,3)]),E)]),
"write-until-one":g(N,[("domain",("domain",9)),*u([("free",("domain",9))],None,[("write",N,3)]),*E]),
"read-until-one":g(N,[("domain",("domain",9)),*u([("free",("domain",9))],None,[("read",N)]),*E]),
}
for k,st in P.items():
    m.simulate(st)
    open(f"/tmp/w/iso-{k}.nl","w").write(m.Source(st,ends=("destroy",),writes=("store",)).text)
    r=subprocess.run([sys.argv[1],f"/tmp/w/iso-{k}.nl"],capture_output=True,text=True)
    print(f"{k:20}",r.returncode,r.stderr.split("\n")[0].split(".nl:")[-1][:110])
print()
for name in ("if-both","write-until","read-until-one","if-one"):
  for sd in range(12):
    f=f"/tmp/w/iso-mix.nl"; open(f,"w").write(m.Source(P[name],seed=sd).text)
    r=subprocess.run([sys.argv[1],f],capture_output=True,text=True)
    if r.returncode: open(f"/tmp/w/mix-{name}-{sd}.nl","w").write(open(f).read()); print(name,sd,r.stderr.split("\n")[0].split(".nl:")[-1][:110])
