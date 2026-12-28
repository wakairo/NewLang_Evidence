import subprocess,itertools
PAD=" ".join(f"if (m == usize({i})) {{ unit }} else {{ unit }};" for i in range(90))
def chk(s,b):
    r=subprocess.run([b+'/newlangc','--check','/dev/stdin'],input=s.encode(),capture_output=True); return r.returncode,(r.stdout+r.stderr).decode()[11:90]
M="\nfn main() -> i32 { i32(0) }\n"
W="struct W { size: usize, other: usize }\nsum R { Good(usize), Bad }\nsum B2 { Yes, No }\n"
C={ # callee, use giving m - x
 'bool':("fn c(x: usize, m: usize) -> bool { %s x <= m }","if (%s) { m - x } else { usize(0) }"),
 'boolif':("fn c(x: usize, m: usize) -> bool { %s if (x <= m) { true } else { false } }","if (%s) { m - x } else { usize(0) }"),
 'boolret':("fn c(x: usize, m: usize) -> bool { %s if (m < x) { return false; } else { }; true }","if (%s) { m - x } else { usize(0) }"),
 'num':("fn c(x: usize, m: usize) -> usize { %s if (x <= m) { x } else { usize(0) } }","m - %s"),
 'numret':("fn c(x: usize, m: usize) -> usize { %s if (m < x) { return usize(0); } else { }; x }","m - %s"),
 'opt':("fn c(x: usize, m: usize) -> Option<usize> { %s if (x <= m) { Option<usize>::Some(x) } else { Option<usize>::None } }","match %s { Some(v) => { m - v }, None => { usize(0) } }"),
 'optarg':("fn c(x: usize, m: usize) -> Option<usize> { %s if (x <= m) { Option<usize>::Some(x) } else { Option<usize>::None } }","match %s { Some(v) => { m - x }, None => { usize(0) } }"),
 'tag':("fn c(x: usize, m: usize) -> B2 { %s if (x <= m) { B2::Yes } else { B2::No } }","match %s { Yes => { m - x }, No => { usize(0) } }"),
 'struct':("fn c(x: usize, m: usize) -> W { %s if (x <= m) { W { size: x, other: usize(0) } } else { W { size: usize(0), other: usize(0) } } }","let w = %s; m - w.size"),
 'low':("fn c(x: usize, m: usize) -> usize { %s if (x <= m) { m } else { x } }","let r = %s; r - x"),
 'chain':("fn c(x: usize, m: usize) -> usize { %s if (x <= m) { m } else { x } }","let r = %s; if (r <= usize(100)) { usize(100) - x } else { usize(0) }"),
 'chain1':("fn c(x: usize, m: usize) -> usize { %s if (x <= m) { m } else { x } }","let r = %s; if (r <= usize(100)) { let q = m; usize(200) - x } else { usize(0) }"),
 'assert':("fn c(x: usize, m: usize) -> usize { %s assert(x <= m); m }","let r = %s; m - x"),
}
OUT="fn o(x: usize, m: usize) -> %s { c(x, m) }"
n=lost=0
for name,(c,u) in C.items():
    t=c.split('-> ')[1].split(' {')[0]
    for deep in (0,1):
        f='o(x, m)' if deep else 'c(x, m)'
        for before in ("", f"let a = {f}; ", "let a = c(x, m); ", "let a = c(x, m); let b = o(x, m); ", "let a = c(m, x); "):
            for loop in (0,1):
                body=before+(u%f)
                if loop: body="loop (i = usize(0)) { if (i == usize(3)) { break i; } else { }; let z = { "+body+" }; continue(i + usize(1)); }"
                s=W+c%PAD+"\n"+OUT%t+f"\nfn f(x: usize, m: usize) -> usize {{ {body} }}"+M
                r=[chk(s,b) for b in ('c0','nb','nor')]; n+=1
                if len({x[0] for x in r})>1: print(name,deep,repr(before),loop,[x[0] for x in r])
                elif before=="" and not loop: print('   ',name,deep,r[0])
print(n)
