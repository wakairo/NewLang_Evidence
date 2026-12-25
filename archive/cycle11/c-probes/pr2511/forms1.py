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
# body of fn f(n: usize, m: usize, c: bool) -> unit ; 1=must refuse
"leak_arm":(1,w("if (c) { release_heap(b) } else { unit }","n")),
"leak_second_none":(1,w("match try_heap_array<u8>(m) { None => { unit }, Some(d) => { release_heap(d); release_heap(b) }, }","n")),
"double":(1,w("release_heap(b); release_heap(b)","n")),
"double_struct":(1,w("let t = Text { data: b, used: usize(0) }; end(t); end(t)","n")),
"use_after":(1,w("let k = loan_read(b) { |r| len(array_span(r)) }; release_heap(b); let j = loan_read(b) { |r| len(array_span(r)) }; unit","n")),
"release_in_loan":(1,w("loan_read(b) { |r| release_heap(b) }; unit","n")),
"move_in_loan":(1,w("loan_read(b) { |r| { let z = id(b); release_heap(z) } }; unit","n")),
"span_escape":(1,w("let s = loan_read(b) { |r| array_span(r) }; release_heap(b); let k = len(s); unit","n")),
"len_mix":(1,w2("if (usize(0) < m) { let x = loan_read(b) { |r| read(element(array_span(r), usize(0))) }; unit } else { unit }; release_heap(b); release_heap(d)")),
"len_mix_ok":(0,w2("if (usize(0) < n) { let x = loan_read(b) { |r| read(element(array_span(r), usize(0))) }; unit } else { unit }; release_heap(b); release_heap(d)")),
"len_arm_mix":(1,w2("let e = if (c) { release_heap(d); b } else { release_heap(b); d }; if (usize(0) < n) { let x = loan_read(e) { |r| read(element(array_span(r), usize(0))) }; unit } else { unit }; release_heap(e)")),
"len_arm_ok":(0,w2("let e = if (c) { release_heap(d); b } else { release_heap(b); d }; loan_read(e) { |r| { let s = array_span(r); if (usize(0) < len(s)) { let x = read(element(s, usize(0))); unit } else { unit } } }; release_heap(e)")),
"swap_struct_len":(1,w2("let t = Two { p: b, q: d }; let Two { p, q } = t; if (usize(0) < n) { let x = loan_read(q) { |r| read(element(array_span(r), usize(0))) }; unit } else { unit }; release_heap(p); release_heap(q)")),
"swap_struct_ok":(0,w2("let t = Two { p: d, q: b }; let Two { p, q } = t; if (usize(0) < n) { let x = loan_read(q) { |r| read(element(array_span(r), usize(0))) }; unit } else { unit }; release_heap(p); release_heap(q)")),
"id_len":(1,w("let z = id(b); let x = loan_read(z) { |r| read(element(array_span(r), usize(0))) }; release_heap(z)","n")),
"store_whole":(1,w2("let t = Text { data: b, used: usize(0) }; loan_write(t) { |r| store(r, Text { data: d, used: usize(1) }) }; end(t)")),
"replace_field":(1,w2("let t = Text { data: b, used: usize(0) }; let o = loan_write(t) { |r| replace(r@data, d) }; release_heap(o); end(t)")),
"swap_fields":(1,w2("let t = Two { p: b, q: d }; loan_write(t) { |r| swap(r@p, r@q) }; let Two { p, q } = t; release_heap(p); release_heap(q)")),
"field_copy":(1,w("let t = Text { data: b, used: usize(0) }; let z = t@data; release_heap(z); end(t)","n")),
"deref_copy":(1,w("let t = Text { data: b, used: usize(0) }; let z = loan_read(t) { |r| read(r@data) }; release_heap(z); end(t)","n")),
"read_whole":(1,w("let t = Text { data: b, used: usize(0) }; let z = loan_read(t) { |r| read(r) }; end(z); end(t)","n")),
"alias_write":(0,w("loan_write(b) { |r| { let s = array_span(r); let u = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)); assert(read(element(u, usize(0))) == u8(7)); unit } else { unit } } }; release_heap(b)","n")),
"zero_fact_stale":(0,w("loan_write(b) { |r| fill(array_span(r), u8(9)) }; let k = loan_read(b) { |r| at(array_span(r), usize(0)) }; if (usize(0) < n) { assert(k == u8(9)); unit } else { assert(k == u8(0)); unit }; release_heap(b)","n")),
"zeroed":(0,w("let k = loan_read(b) { |r| at(array_span(r), usize(1)) }; assert(k == u8(0)); release_heap(b)","n")),
"opt_leak":(1,"let o = mk(n); unit"),
"opt_two":(1,"let o = mk(n); match o { None => { unit }, Some(b) => { release_heap(b) }, }; match o { None => { unit }, Some(b) => { release_heap(b) }, }"),
"opt_ok":(0,"let o = mk(n); match o { None => { unit }, Some(b) => { release_heap(b) }, }"),
"opt_wild_leak":(1,"let o = mk(n); match o { None => { unit }, Some(b) => { let k = loan_read(b) { |r| len(array_span(r)) }; unit }, }"),
"early_ret":(1,w("if (c) { return unit; } else { unit }; release_heap(b)","n")),
"early_ret_ok":(0,w("if (c) { release_heap(b); return unit; } else { unit }; release_heap(b)","n")),
"loop_release":(1,w("loop (i = usize(0)) { if (i < m) { release_heap(b); continue(i + usize(1)); } else { break unit; } }","n")),
"loop_alloc_leak":(1,"loop (i = usize(0)) { if (i < usize(3)) { match try_heap_array<u8>(n) { None => { continue(i + usize(1)); }, Some(b) => { continue(i + usize(1)); }, } } else { break unit; } }"),
"loop_break_owner":(1,w("let r = loop (i = usize(0)) { if (i < m) { continue(i + usize(1)); } else { if (c) { break b; } else { break b; } } }; unit","n")),
"loop_break_ok":(0,w("let r = loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break b; } }; release_heap(r)","n")),
"unused_op_result":(1,w("id(b); unit","n")),
"assert_len":(1,w("let s0 = loan_read(b) { |r| len(array_span(r)) }; release_heap(b); match try_heap_array<u8>(m) { None => { unit }, Some(e) => { if (usize(0) < s0) { let x = loan_read(e) { |r| read(element(array_span(r), usize(0))) }; unit } else { unit }; release_heap(e) }, }","n")),
"len_rebound":(1,w("let n2 = n - usize(1); let x = loan_read(b) { |r| read(element(array_span(r), n2)) }; release_heap(b)","n")),
"sub_ok":(0,w("if (usize(2) < n) { loan_write(b) { |r| { let s = subspan(array_span(r), usize(1), n - usize(1)); store(element(s, usize(1)), u8(3)); unit } }; unit } else { unit }; release_heap(b)","n")),
"sub_bad":(1,w("if (usize(2) < n) { loan_write(b) { |r| { let s = subspan(array_span(r), usize(1), n); unit } }; unit } else { unit }; release_heap(b)","n")),
"nested_struct":(0,w("let t = Out { t: Text { data: b, used: n }, k: usize(1) }; let Out { t: u, k } = t; end(u)","n")),
"two_call_same":(1,w("two(b, b)","n")),
"huge":(0,"match try_heap_array<usize>(usize(2305843009213693952)) { None => { unit }, Some(b) => { release_heap(b) }, }"),
"wrap":(0,"match try_heap_array<usize>(usize(18446744073709551615)) { None => { unit }, Some(b) => { let k = loan_read(b) { |r| len(array_span(r)) }; release_heap(b) }, }"),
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
