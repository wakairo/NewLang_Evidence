import subprocess,re,sys
N="/tmp/b11b/newlangc"
P="""struct Text { data: HeapArray<u8>, used: usize }
struct Two { p: HeapArray<u8>, q: HeapArray<u8> }
struct Out { t: Text, k: usize }
fn at(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }
fn fill(s: span<write,u8>, x: u8) -> unit { loop (i = usize(0)) { if (i < len(s)) { store(element(s, i), x); continue(i + usize(1)); } else { break unit; } } }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn end(t: Text) -> unit { let Text { data, used } = t; release_heap(data) }
fn id(b: HeapArray<u8>) -> HeapArray<u8> { b }
fn sz(t: ref<read,Text>) -> usize { len(array_span(t@data)) }
"""
def w(body,n="a"): return f"match try_heap_array<u8>({n}) {{ None => {{ unit }}, Some(b) => {{ {body} }}, }}"
def w2(body): return w("match try_heap_array<u8>(m) { None => { release_heap(b) }, Some(d) => { "+body+" }, }","n")
T={
"alias_ok":(0,w("loan_write(b) { |r| { let s = array_span(r); let u = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)); let x = read(element(u, usize(0))); assert(x == u8(7)); unit } else { unit } } }; release_heap(b)","n")),
"alias_stale":(1,w("loan_write(b) { |r| { let s = array_span(r); let u = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(3)); store(element(u, usize(0)), u8(200)); let x = u8(250) + read(element(s, usize(0))); unit } else { unit } } }; release_heap(b)","n")),
"alias_idx":(1,w("if (m < n) { loan_write(b) { |r| { let s = array_span(r); store(element(s, m), u8(200)); if (usize(0) < len(s)) { let x = u8(250) + read(element(s, usize(0))); unit } else { unit } } } } else { unit }; release_heap(b)","n")),
"zero_known":(1,w("if (usize(1) < n) { loan_write(b) { |r| { let s = array_span(r); fill(s, u8(200)); let x = u8(250) + read(element(s, usize(1))); unit } } } else { unit }; release_heap(b)","n")),
"field_used":(1,w("let t = Text { data: b, used: usize(0) }; loan_write(t) { |r| { store(r@used, m); let s = array_span(r@data); if (t@used < len(s)) { let x = read(element(s, m)); unit } else { unit } } }; end(t)","n")),
"field_used_stale":(1,w("let t = Text { data: b, used: usize(0) }; loan_write(t) { |r| { let s = array_span(r@data); let k = read(r@used); if (k < len(s)) { store(r@used, m); let x = read(element(s, read(r@used))); unit } else { unit } } }; end(t)","n")),
"field_used_ok":(0,w("let t = Text { data: b, used: usize(0) }; loan_write(t) { |r| { let s = array_span(r@data); store(r@used, m); let k = read(r@used); if (k < len(s)) { let x = read(element(s, k)); unit } else { unit } } }; end(t)","n")),
"struct_after_loan":(0,w("let t = Text { data: b, used: usize(0) }; loan_write(t@data) { |r| fill(array_span(r), u8(5)) }; let k = loan_read(t) { |r| sz(r) }; assert(k == n); end(t)","n")),
}
P+="fn two(x: HeapArray<u8>, y: HeapArray<u8>) -> unit { release_heap(x); release_heap(y) }\n"
CALLS=[(0,0,"true"),(1,0,"true"),(0,1,"false"),(3,5,"true"),(5,3,"false")]
def run(name,t):
    open(name,"w").write(t); p=subprocess.run([N,"--check",name],capture_output=True,text=True); e=p.stderr+p.stdout
    m=re.search(r"\]?: error\((\w+)\)\[(.*?)\]",e); return p.returncode,(m.groups() if m else "")
for k,(bad,b) in T.items():
    d=P+f"fn f(n: usize, m: usize, c: bool) -> unit {{ {b} }}\n"
    full=d+"fn main() -> unit { "+" ".join(f"f(usize({a}), usize({e}), {c});" for a,e,c in CALLS)+" unit }\n"
    r0=run(k+"_def.nl",d+"fn main() -> unit { unit }\n"); r1=run(k+".nl",full); ex=""
    if r1[0]==0:
        q=subprocess.run([N,"--emit-c17-to",k+".c",k+".nl"],capture_output=True,text=True)
        if q.returncode: ex="C17 FAIL "+(q.stderr+q.stdout)[:80]
        else:
            g=subprocess.run(["gcc-14","-std=c17","-Wall","-Wextra","-Wpedantic","-Werror","-fsanitize=address,undefined","-g",k+".c","-o",k+".x"],capture_output=True,text=True)
            if g.returncode: ex="GCC "+g.stderr[:200]
            else:
                z=subprocess.run(["./"+k+".x"],capture_output=True,text=True,env={"ASAN_OPTIONS":"allocator_may_return_null=1"}); ex=f"run {z.returncode} {z.stderr[:150]}"
    flag="" if (bad and r0[0]==3 and r1[0]==3) or (not bad and r0[0]==0 and ex.startswith("run 0")) else "  <<<<"
    print(("BAD " if bad else "ok  ")+k,r0,r1 if r1!=r0 else "=",ex,flag)
