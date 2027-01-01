#!/usr/bin/env python3
"""The changes of `choose` whose outcome was fixed in #2568, with a HeapArray. Writes the programs and prints what grounds.py finds.
usage: variants.py NEWLANGC OUTDIR"""
import os,sys
import grounds as G
cc,out=sys.argv[1:]; os.makedirs(out,exist_ok=True)
HEAD="struct Claim { data: HeapArray<u8>, seal: u8 }\nfn shut(c: Claim) -> u8 { let Claim { data, seal } = c; release_heap(data); seal }\n"
CH="fn choose(a: Claim, b: Claim, p: bool, w: ref<write,u8>) -> Claim { if (p) { let x = shut(b); a } else { let y = shut(a); b } }\n"
CALL="let k = choose(a, b, i < u8(3), w);"; IN="let k = if (i < u8(3)) { let x = shut(b); a } else { let y = shut(a); b };"
def go(sel): return "fn work(i: u8, w: ref<write,u8>, h: HeapArray<u8>, g: HeapArray<u8>) -> u8 { let a = Claim { data: h, seal: u8(5) }; let b = Claim { data: g, seal: u8(6) }; "+sel+" let n = shut(k); n + u8(249) }\n"
END="""export(c) fn go(i: u8, nonnull w: ref<write,u8>) -> u8 { match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(h) => { match try_heap_array<u8>(usize(4)) { None => { release_heap(h); u8(0) }, Some(g) => { work(i, w, h, g) }, } }, } }
"""
def prog(ch,sel=CALL,head=HEAD): return head+ch+go(sel)+END
was=prog(CH); arm=lambda a,b:CH.replace("{ let x = shut(b); a } else { let y = shut(a); b }",f"{{ {a} }} else {{ {b} }}")
ONE=arm("let x = shut(b); a","let y = shut(b); a")
V={"extracted":(prog("",IN),was),"put back":(was,prog("",IN)),
 "arms swapped":(was,prog(arm("let y = shut(a); b","let x = shut(b); a"))),
 "always a":(was,prog(arm("let x = shut(b); a","let y = shut(b); a"))),
 "one is not closed":(was,prog(arm("a","let y = shut(a); b"))),
 "writes 200 into a first":(was,prog(arm("let x = shut(b); let Claim { data, seal } = a; Claim { data: data, seal: u8(200) }","let y = shut(a); b"))),
 "writes 4 into a first":(was,prog(arm("let x = shut(b); let Claim { data, seal } = a; Claim { data: data, seal: u8(4) }","let y = shut(a); b"))),
 "writes elsewhere":(was,prog(arm("store(w, u8(1)); let x = shut(b); a","let y = shut(a); b"))),
 "names swapped":(prog(ONE,CALL),prog(ONE.replace("a: Claim, b: Claim","b: Claim, a: Claim"),CALL)),
 "shut by another way":(was,prog(CH,head=HEAD.replace("release_heap(data); seal }","let s = seal; release_heap(data); s }"))),
 "shut gives 0":(was,prog(CH,head=HEAD.replace("release_heap(data); seal }","release_heap(data); u8(0) }")))}
for k,(x,y) in V.items():
    f=[os.path.join(out,k.replace(" ","-")+e) for e in("-before.nl","-after.nl")]
    for p,t in zip(f,(x,y)): open(p,"w").write(t)
    print("==",k)
    for n,(s,d) in G.grounds(*(G.audit(cc,p) for p in f)).items(): print(f"   {s:9} {n}: {d}")
