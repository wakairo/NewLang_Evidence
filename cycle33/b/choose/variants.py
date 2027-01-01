#!/usr/bin/env python3
"""The changes of `choose` whose outcome was fixed in #2568, with a HeapArray. Writes the programs and prints what grounds.py finds.
usage: variants.py NEWLANGC OUTDIR [struct|sum|ptr]"""
import os,sys
import grounds as G
cc,out=sys.argv[1:3]; kind=(sys.argv[3:]+["struct"])[0]; os.makedirs(out,exist_ok=True)
HEAP="struct Claim { data: HeapArray<u8>, seal: u8 }\n"; OPEN="let Claim { data, seal } = c; "
KINDS={}
# struct: a HeapArray in a struct. sum: the same struct in a variant; the caller matches it. ptr: the cabinet of the owner's request.
KINDS["struct"]=dict(T="Claim",head=HEAP+"fn shut(c: Claim) -> u8 { "+OPEN+"release_heap(data); seal }\n",
 put=lambda n:"let Claim { data, seal } = a; Claim { data: data, seal: u8(%d) }"%n,
 other=("release_heap(data); seal }","let s = seal; release_heap(data); s }"),zero=("release_heap(data); seal }","release_heap(data); u8(0) }"),
 args="h: HeapArray<u8>, g: HeapArray<u8>",make="let a = Claim { data: h, seal: u8(5) }; let b = Claim { data: g, seal: u8(6) }; ",use="let n = shut(k); n + u8(249)")
KINDS["sum"]=dict(T="Cabinet",head=HEAP+"sum Cabinet { Vacant, Sealed(Claim), }\nfn empty(c: Claim) -> u8 { "+OPEN+"release_heap(data); seal }\nfn shut(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(claim) => { empty(claim) }, } }\n",
 put=lambda n:"match a { Vacant => { Cabinet::Vacant }, Sealed(claim) => { let Claim { data, seal } = claim; Cabinet::Sealed(Claim { data: data, seal: u8(%d) }) }, }"%n,
 other=("release_heap(data); seal }","let s = seal; release_heap(data); s }"),zero=("release_heap(data); seal }","release_heap(data); u8(0) }"),
 args="h: HeapArray<u8>, g: HeapArray<u8>",make="let a = Cabinet::Sealed(Claim { data: h, seal: u8(5) }); let b = Cabinet::Sealed(Claim { data: g, seal: u8(6) }); ",
 use="match k { Vacant => { u8(0) }, Sealed(claim) => { let n = empty(claim); n + u8(249) }, }")
OWN=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"inputs/own-after.nl")).read().split("fn choose")[0].replace("close_letter","shut")
KINDS["ptr"]=dict(T="Cabinet",head=OWN,put=lambda n:"match a { Vacant => { Cabinet::Vacant }, Sealed(claim) => { let Claim { root, room, rule } = claim; loan_read(rule) { |stable| let actual = ref_from_ptr(write, root, stable); store(actual, Letter { seal: u8(%d) }) }; Cabinet::Sealed(Claim { root: root, room: room, rule: rule }) }, }"%n,
 other=("            letter@seal","            let s = letter@seal; s"),zero=("            letter@seal","            u8(0)"),
 args="",make="let a = open_letter(u8(5)); let b = open_letter(u8(6)); ",use="let n = shut(k); n + u8(249)")
K=KINDS[kind]; T=K["T"]; HEAD=K["head"]
CH=f"fn choose(a: {T}, b: {T}, p: bool, w: ref<write,u8>) -> {T} {{ if (p) {{ let x = shut(b); a }} else {{ let y = shut(a); b }} }}\n"
CALL="let k = choose(a, b, i < u8(3), w); "; IN="let k = if (i < u8(3)) { let x = shut(b); a } else { let y = shut(a); b }; "
def go(sel): return "fn work(i: u8, w: ref<write,u8>"+(", "+K["args"] if K["args"] else "")+") -> u8 { "+K["make"]+sel+K["use"]+" }\n"
END="export(c) fn go(i: u8, nonnull w: ref<write,u8>) -> u8 { "+("match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(h) => { match try_heap_array<u8>(usize(4)) { None => { release_heap(h); u8(0) }, Some(g) => { work(i, w, h, g) }, } }, }" if K["args"] else "work(i, w)")+" }\n"
def prog(ch,sel=CALL,head=HEAD): return head+ch+go(sel)+END
was=prog(CH); arm=lambda a,b:CH.replace("{ let x = shut(b); a } else { let y = shut(a); b }",f"{{ {a} }} else {{ {b} }}")
ONE=arm("let x = shut(b); a","let y = shut(b); a")
V={"extracted":(prog("",IN),was),"put back":(was,prog("",IN)),
 "arms swapped":(was,prog(arm("let y = shut(a); b","let x = shut(b); a"))),
 "always a":(was,prog(arm("let x = shut(b); a","let y = shut(b); a"))),
 "one is not closed":(was,prog(arm("a","let y = shut(a); b"))),
 "writes 200 into a first":(was,prog(arm("let x = shut(b); "+K["put"](200),"let y = shut(a); b"))),
 "writes 4 into a first":(was,prog(arm("let x = shut(b); "+K["put"](4),"let y = shut(a); b"))),
 "writes elsewhere":(was,prog(arm("store(w, u8(1)); let x = shut(b); a","let y = shut(a); b"))),
 "names swapped":(prog(ONE,CALL),prog(ONE.replace(f"a: {T}, b: {T}",f"b: {T}, a: {T}"),CALL)),
 "shut by another way":(was,prog(CH,head=HEAD.replace(*K["other"]))),
 "shut gives 0":(was,prog(CH,head=HEAD.replace(*K["zero"])))}
if kind=="ptr": # a function that takes this cabinet and any ref is refused (P8-SIGNATURE-PRECISION), so these programs have no `w`
    del V["writes elsewhere"]
    V={k:[t.replace(", w: ref<write,u8>","").replace(", nonnull w: ref<write,u8>","").replace("i < u8(3), w)","i < u8(3))").replace("work(i, w)","work(i)") for t in p] for k,p in V.items()}
for k,(x,y) in V.items():
    f=[os.path.join(out,k.replace(" ","-")+e) for e in("-before.nl","-after.nl")]
    for p,t in zip(f,(x,y)): open(p,"w").write(t)
    print("==",k)
    for n,(s,d) in G.grounds(*(G.audit(cc,p) for p in f)).items(): print(f"   {s:9} {n}: {d}")
