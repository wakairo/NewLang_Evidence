import sys,subprocess; sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2455'); sys.dont_write_bytecode=True
import forms as m
N=("node",0,"Node",0); D=("domain",0); E=[("free",N),("free",D)]; U=("node",0,"u8",0); EU=[("free",U),("free",D)]
def g(n,some): return [("grant",n,[D],5,[],some)]
P={}
for T,n,e in(("Node",N,E),("u8",U,EU)):
    for w in m.WRITES: P[f"{T}-w-{w}"]=(g(n,[("write",n,3),*e]),("destroy",),(w,))
    for x in m.ENDS: P[f"{T}-e-{x}"]=(g(n,e),(x,),("store",))
    for x in m.ENDS: P[f"{T}-until-{x}"]=(g(n,[("until","x < u8(3)",[("read",n)],e,e)]),(x,),("store",))
    for w in m.WRITES: P[f"{T}-until-w-{w}"]=(g(n,[("until","x < u8(3)",[("write",n,4)],e,e)]),("destroy",),(w,))
raw=("raw",5,"u8")
P["until-raw"]=([("grant",raw,[],1,[],[("until","x < u8(3)",[],[("free",raw)],[("free",raw)])])],("destroy",),("store",))
P["until-raw-in"]=([("grant",raw,[],1,[],[("until","x < u8(3)",[("grant",("raw",6,"u8"),[],1,[],[("free",("raw",6,"u8"))])],[("free",raw)],[("free",raw)])])],("destroy",),("store",))
P["until-node-in"]=(g(N,[("until","x < u8(3)",[("grant",("raw",6,"u8"),[],1,[],[("free",("raw",6,"u8"))])],E,E)]),("destroy",),("store",))
P["until-dom"]=([("domain",D),("until","x < u8(3)",[],[("free",D)],[("free",D)])],("destroy",),("store",))
for k,(st,e,w) in P.items():
    open(f"/tmp/w/iso-{k}.nl","w").write(m.Source(st,ends=e,writes=w).text)
    r=subprocess.run([sys.argv[1],f"/tmp/w/iso-{k}.nl"],capture_output=True,text=True)
    print(f"{k:20}",r.returncode,r.stderr.split("\n")[0].split(".nl:")[-1][:110])
