import subprocess,time,re
exec(open("gen.py").read().split('for k in')[0])
CC=sys.argv[1]
def base(k):
    s=subprocess.run(["git","-C",R,"show",P+k+"/v0_immediate_close.nl"],capture_output=True,text=True).stdout; return s[:s.index("fn other(")]
CH="fn choose(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { if (p) { let x = close_letter(b); a } else { let y = close_letter(a); b } }\n"
IN="let k = if (i < u8(3)) { let x = close_letter(b); a } else { let y = close_letter(a); b };"; CA="let k = choose(a, b, i < u8(3));"
go=lambda l,t:"export(c) fn go(i: u8) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); "+l+" "+t+" }\n"
def run(n,t):
    open(n+".nl","w").write(t); o=[]
    for a in(["--check",n+".nl"],["--emit-c-library","out",n+".nl"]):
        s=time.time(); q=subprocess.run(["bash","-c","ulimit -v 6000000; exec timeout 60 \"$@\"","x",CC]+a,capture_output=True,text=True); m=re.search(r"\[([\w-]+)\]",q.stderr); o.append(f"{q.returncode}{' '+m[1] if m else ''} {time.time()-s:.2f}s")
    print(f"{n:28}",*o,sep=" | ",flush=True)
if __name__=="__main__":
    for k in("own","heap"):
        for w,l,d in(("inline",IN,""),("call",CA,CH)):
            run(f"{k}-{w}-use",base(k)+d+go(l,"close_letter(k)"))
            run(f"{k}-{w}-range",base(k)+d+go(l,"let n = close_letter(k); n + u8(249)"))
            run(f"{k}-{w}-range_bad",base(k)+d+go(l,"let n = close_letter(k); n + u8(250)"))
            run(f"{k}-{w}-between",base(k)+d+go(l,"let m = u8(1); let q = k; let n = close_letter(q); n"))
    H=lambda L:"fn mk(n: bool) -> Option<HeapArray<u8>> { try_heap_array<u8>(usize(4)) }\n"
    len_=lambda la,lb,ix,call:("fn pick(a: HeapArray<u8>, b: HeapArray<u8>, p: bool) -> HeapArray<u8> { if (p) { release_heap(b); a } else { release_heap(a); b } }\n" if call else "")+f"export(c) fn go(i: u8) -> u8 {{ match try_heap_array<u8>(usize({la})) {{ None => {{ u8(0) }}, Some(a) => {{ match try_heap_array<u8>(usize({lb})) {{ None => {{ release_heap(a); u8(0) }}, Some(b) => {{ let k = "+("pick(a, b, i < u8(3))" if call else "if (i < u8(3)) { release_heap(b); a } else { release_heap(a); b }")+f"; let v = loan_read(k) {{ |r| read(element(array_span(r), usize({ix}))) }}; release_heap(k); v }}, }} }}, }} }}\n"
    for w in(0,1):
        for la,lb,ix in((4,4,3),(4,8,3),(4,8,5)): run(f"len-{'call' if w else 'inline'}-{la}-{lb}-at{ix}",len_(la,lb,ix,w))
    for k in("heap","own"):
        for n in(1,2,4,6,8):
            b="".join(f"let a{j} = open_letter(u8({j})); let b{j} = open_letter(u8({j+1})); " for j in range(n))+"".join(f"let k{j} = if (i < u8({j+3})) {{ let x = close_letter(b{j}); a{j} }} else {{ let y = close_letter(a{j}); b{j} }}; " for j in range(n))+"".join(f"let n{j} = close_letter(k{j}); " for j in range(n))
            run(f"{k}-alive-{n}",base(k)+"export(c) fn go(i: u8) -> u8 { "+b+"u8(0) }\n")
