#!/usr/bin/env python3
"""link-walking loop inside a loan, on the throwaway compiler copy.
Each case: expected verdict, body. '+' cases are also run under ASan/UBSan."""
import subprocess, sys, os, re, concurrent.futures as cf
NC=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
O="Option<ptr<Node>>"
def alloc(k,inner,free):
    return f"""match try_allocate_one<Node>() {{ None => {{ {free} unit }}, Some(b{k}) => {{
 let OneBacking {{ allocation, raw }} = b{k}; let al{k} = allocation; let sl{k} = into_slot<Node>(raw);
 {inner} }} }}"""
def fr(k): return f"let f{k} = erase_slot<Node>(sl{k}); deallocate(al{k}, f{k});"
def init(k,d,link,v): return f"let p{k} = loan_read({d}) {{ |s| initialize(sl{k}, Node {{ next: {link}, v: u32({v}) }}, s) }};\n"
NONE=O+"::None"
def some(p): return f"{O}::Some({p})"
def end(k):
    d="other" if k==3 else "life"
    return _end(k,d)
def _end(k,d): return f"let vac{k} = loan_exclusive_read({d}) {{ |e| destroy(p{k}, e) }}; let z{k} = erase_slot<Node>(vac{k}); deallocate(al{k}, z{k});\n"
FIN="finalize_domain(life); finalize_domain(other);\n"
def prog(body, tear=True):
    setup="let life = lifetime_domain(); let other = lifetime_domain();\n"+init(1,"life",NONE,1)+init(2,"life",some("p1"),2)+init(3,"other",NONE,3)
    b=setup+body+(end(2)+end(1)+end(3)+FIN if tear else "")+" unit"
    return "struct Seen { nx: Option<ptr<Node>>, v: u32 }\nstruct Node { next: "+O+", v: u32 }\nfn main() -> unit {\n"+alloc(1,alloc(2,alloc(3,b,fr(2)+fr(1)),fr(1)),"")+"\n}\n"
WALK="let r = ref_from_ptr(read, q, s); let n = read(r@next); continue(n);"
def loop(some_arm, none="break unit;", first=some("p2"), pre="", dom="life"):
    return f"loan_read({dom}) {{ |s| {pre} let first = {first}; loop (cur = first) {{ match cur {{ None => {{ {none} }}, Some(q) => {{ {some_arm} }} }} }} }};\n"
T=end(2)+end(1)+end(3)+FIN
def noloan(arm,none): return f"let first = {some('p2')}; loop (cur = first) {{ match cur {{ None => {{ {none} break unit; }}, Some(q) => {{ {arm} }} }} }};\n"
CB="""let g = loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let nx = read(r@next); let v = read(r@v); let o = Seen { nx: nx, v: v }; o }; let n = g@nx; let v = g@v; """
USE="let y = loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let v = read(r@v); v };"
def cyc(arm): return prog(noloan(CB+"if (v == u32(1)) { "+arm+" break unit; } else { continue(n); }",T),False)
def wr(p,link): return f"let w = ref_from_ptr(write, {p}, s); replace(w@next, {link});"
FIND="let last = loan_read(life) { |s| let first = "+some('p2')+"; let out = loop (cur = first) { match cur { None => { break first; }, Some(q) => { let r = ref_from_ptr(read, q, s); let n = read(r@next); let v = read(r@v); if (v == u32(1)) { break cur; } else { continue(n); }; } } }; out };\n"
def use(x,extra=""): return "match "+x+" { None => { unit }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let v = read(r@v); "+extra+"}; unit } };\n"
FN="fn length(first: Option<ptr<Node>>, s: ref<read, LifetimeDomain>) -> u32 { let t = loop (cur = first, a = u32(0)) { match cur { None => { break a; }, Some(q) => { let r = ref_from_ptr(read, q, s); let n = read(r@next); let small = a < u32(100); if (small) { let b = a + u32(1); continue(n, b); } else { break a; } } } }; t }\n"
C={
 "walk":("+",prog(loop(WALK))),
 "walk_p1":("+",prog(loop(WALK,first=some("p1")))),
 "other_dom":("-",prog(loop(WALK,first=some("p3")))),
 "other_loan":("-",prog(loop(WALK,dom="other"))),
 "carry_other":("-",prog(loop(f"let r = ref_from_ptr(read, q, s); let n = read(r@next); let m = {some('p3')}; continue(m);"))),
 "carry_known":("+",prog(loop(f"let r = ref_from_ptr(read, q, s); let v = read(r@v); let n = read(r@next); let m = {some('p1')}; if (v == u32(1)) {{ break unit; }} else {{ continue(m); }};"))),
 # heap broken before the loop: p2.next names a node of the other Domain
 "heap_other":("-",prog("loan_read(life) { |s| "+wr("p2",some("p3"))+" };\n"+loop(WALK))),
 "heap_other2":("-",prog("loan_read(life) { |s| "+wr("p1",some("p3"))+" };\n"+loop(WALK))),
 "dangling2":("-",prog("loan_read(life) { |s| "+wr("p1",some("p3"))+" };\n"+end(3)+loop(WALK)+end(2)+end(1)+FIN,False)),
 "carry_other2":("-",prog(loop(f"let r = ref_from_ptr(read, q, s); let v = read(r@v); let m = {some('p2')}; if (v == u32(1)) {{ break unit; }} else {{ continue(m); }};",first=some("p3")))),
 "carry_other3":("-",prog(loop(f"let r = ref_from_ptr(read, q, s); let v = read(r@v); let m = {some('p3')}; let k = {some('p1')}; if (v == u32(2)) {{ continue(m); }} else {{ if (v == u32(3)) {{ continue(k); }} else {{ break unit; }}; }};"))),
 "heap_fixed":("+",prog("loan_read(life) { |s| "+wr("p2",some("p3"))+" };\nloan_read(life) { |s| "+wr("p2",some("p1"))+" };\n"+loop(WALK))),
 # heap dangling: p1 ended, p2.next still names it
 "dangling":("-",prog(end(1)+loop(WALK)+end(2)+end(3)+FIN,False)),
 "dangling_cut":("+",prog("loan_read(life) { |s| "+wr("p2",NONE)+" };\n"+end(1)+loop(WALK)+end(2)+end(3)+FIN,False)),
 # end inside the body, with q a member
 "end_then_use":("-",cyc(end(1)+USE+end(2)+end(3)+FIN)),
 "end2_then_use":("-",cyc(end(2)+USE+end(1)+end(3)+FIN)),
 "end_after_use":("+",cyc(USE+end(1)+end(2)+end(3)+FIN)),
 "end_other_then_use":("+",cyc(end(3)+USE+end(1)+end(2)+FIN)),
 "end_then_next":("-",cyc(end(1)+"match n { None => { unit }, Some(q) => { "+USE+" unit } };"+end(2)+end(3)+FIN)),
 # the body destroys an unidentified node
 "end_member":("-",cyc("let vac = loan_exclusive_read(life) { |e| destroy(q, e) }; "+T)),
 # writes in the body
 "body_break_heap":("-",prog(loop("let r = ref_from_ptr(read, q, s); let n = read(r@next); "+wr("p1",some("p3"))+" continue(n);"))),
 "body_write_member":("-",prog(loop("let r = ref_from_ptr(write, q, s); replace(r@next, "+some("p3")+"); continue("+NONE+");"))),
 # escapes
 "break_link_use":("+",prog("let last = "+f"loan_read(life) {{ |s| let first = {some('p2')}; let out = loop (cur = first) {{ match cur {{ None => {{ break first; }}, Some(q) => {{ let r = ref_from_ptr(read, q, s); let n = read(r@next); let v = read(r@v); if (v == u32(1)) {{ break cur; }} else {{ continue(n); }}; }} }} }}; out }};\n"+"match last { None => { unit }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let v = read(r@v); assert(v == u32(1)); }; unit } };\n")),
 "break_link_stale":("-",prog("let last = "+f"loan_read(life) {{ |s| let first = {some('p2')}; let out = loop (cur = first) {{ match cur {{ None => {{ break first; }}, Some(q) => {{ let r = ref_from_ptr(read, q, s); let n = read(r@next); let v = read(r@v); if (v == u32(1)) {{ break cur; }} else {{ continue(n); }}; }} }} }}; out }};\n"+end(2)+end(1)+"match last { None => { unit }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let v = read(r@v); }; unit } };\n"+end(3)+FIN,False)),
 # F's case 9: the content of a place that holds a link is replaced through a loan
 "f9_stale":("-",prog(FIND+"let gone = "+some("p1")+";\n"+"loan_read(life) { |s| "+wr("p2",NONE)+" };\n"+end(1)+"loan_write(last) { |w| replace(w, gone) };\n"+use("last")+end(2)+end(3)+FIN,False)),
 "f9_live":("+",prog(FIND+"let keep = "+some("p2")+";\n"+"loan_read(life) { |s| "+wr("p2",NONE)+" };\n"+end(1)+"loan_write(last) { |w| replace(w, keep) };\n"+use("last","assert(v == u32(2)); ")+end(2)+end(3)+FIN,False)),
 # F's case 7: a member that the loop does not touch
 "f7_untouched":("+",prog(FIND+loop(WALK)+use("last"))),
 "f7_after_end":("-",prog(FIND+loop(WALK)+end(2)+use("last")+end(1)+end(3)+FIN,False)),
 # membership does not stand in for another Domain
 "last_other":("-",prog(FIND+"match last { None => { unit }, Some(q) => { loan_read(other) { |s| let r = ref_from_ptr(read, q, s); let v = read(r@v); }; unit } };\n")),
 # nothing ends in this Domain, another one loses a node
 "last_other_end":("+",prog(FIND+end(3)+use("last")+end(2)+end(1)+FIN,False)),
 "write_past_member":("-",prog(FIND+"match last { None => { unit }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); "+wr("p1",NONE)+" let v = read(r@v); }; unit } };\n")),
 "store_link_member":("?",prog(FIND+"loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, last) };\n"+loop(WALK))),
 # the walk inside a function
 "fn_walk":("+",FN+prog(f"loan_read(life) {{ |s| let first = {some('p2')}; let n = length(first, s); assert(n == u32(2)); }};\n")),
 "fn_walk_member":("+",FN+prog(FIND+"loan_read(life) { |s| let n = length(last, s); assert(n == u32(1)); };\n")),
 "fn_other":("-",FN+prog(f"loan_read(life) {{ |s| let first = {some('p3')}; let n = length(first, s); }};\n")),
 "fn_dangling":("-",FN+prog("loan_read(life) { |s| "+wr("p1",some("p3"))+" };\n"+end(3)+f"loan_read(life) {{ |s| let first = {some('p2')}; let n = length(first, s); }};\n"+end(2)+end(1)+FIN,False)),
 "sum":("+",prog(f"loan_read(life) {{ |s| let first = {some('p2')}; let t = loop (cur = first, a = u32(0)) {{ match cur {{ None => {{ break a; }}, Some(q) => {{ let r = ref_from_ptr(read, q, s); let n = read(r@next); let v = read(r@v); let small = a < u32(100); let low = v < u32(100); if (small) {{ if (low) {{ let b = a + v; continue(n, b); }} else {{ break a; }} }} else {{ break a; }} }} }} }}; assert(t == u32(3)); }};\n")),
}
def one(k):
    want,src=C[k]; f=f"{OUT}/{k}.nl"; open(f,"w").write(src)
    r=subprocess.run([NC,"--check",f],capture_output=True,text=True)
    err=re.search(r"\[([A-Z0-9-]+)\]: *(.*)",r.stderr)
    s="ACCEPT" if r.returncode==0 else "reject "+(err[1] if err else r.stderr[:200])
    if r.returncode==0:
        c=f"{OUT}/{k}.c"; r=subprocess.run([NC,"--emit-c17-to",os.path.abspath(c),f],capture_output=True,text=True)
        if r.returncode: s+=" no-native"
        else:
            g=subprocess.run(["gcc-14","-std=c17","-O0","-g","-w","-fsanitize=address,undefined",c,"-o",c[:-2]],capture_output=True,text=True)
            x=subprocess.run([c[:-2]],capture_output=True,text=True,timeout=10) if not g.returncode else g
            s+=f" run={x.returncode}"+(" "+x.stderr[:200] if x.returncode else "")
    ok = want=="?" or (want=="+")==s.startswith("ACCEPT")
    return k,want,ok,s
with cf.ThreadPoolExecutor(4) as e:
    bad=0
    for k,w,ok,s in e.map(one,C): print(f"{'ok ' if ok else 'BAD'} {w} {k:20} {s}"); bad+=not ok
print("bad",bad)
