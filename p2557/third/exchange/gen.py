import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
N=os.environ.get("N","/tmp/m/upb/newlangc")
H="""struct Text { data: HeapArray<u8>, used: usize }
fn end_text(t: Text) -> unit { let Text { data, used } = t; release_heap(data) }
fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) { None => { false }, Some(big) => { release_heap(replace(t@data, big)); true }, }
}
"""
def wrap(body, sizes=(8,)):
    """body uses Text t (len 8) through w: ref<write,Text>"""
    return "fn main() -> unit { match try_heap_array<u8>(usize(8)) { None => { unit }, Some(b) => { let t = Text { data: b, used: usize(0) }; "+body+" end_text(t) }, } }\n"
CALL=wrap("loan_write(t) { |w| f(w) };")
NEW="match try_heap_array<u8>(usize(%s)) { None => { unit }, Some(big) => { %s } }"
REP="release_heap(replace(t@data, big));"
def F(body, ret="unit", args=""): return H+"fn f(t: ref<write,Text>"+args+") -> "+ret+" { "+body+" }\n"
good={
 "simple": F(NEW%("2",REP))+CALL,
 "span after": F(NEW%("9",REP+"let s = array_span(t@data); store(element(s, usize(8)), u8(1));"))+CALL,
 "span before in block": F("{ let s = array_span(t@data); if (len(s) > usize(0)) { store(element(s, usize(0)), u8(1)); } else { unit } }; "+NEW%("2",REP))+CALL,
 "temp before": F("let n = len(array_span(t@data)); "+NEW%("2",REP)+"; let m = len(array_span(t@data)); let ok = m <= n + usize(0); assert(n == usize(8)); if (m == usize(8)) { unit } else { assert(m == usize(2)); };")+CALL,
 "local array": "fn main() -> unit { match try_heap_array<u8>(usize(3)) { None => { unit }, Some(a) => { match try_heap_array<u8>(usize(5)) { None => { release_heap(a) }, Some(b) => { let old = loan_write(a) { |w| replace(w, b) }; let n = loan_read(a) { |r| len(array_span(r)) }; let k = loan_read(old) { |r| len(array_span(r)) }; assert(n == usize(5)); assert(k == usize(3)); release_heap(a); release_heap(old) } } } } }",
 "early false": F("match try_heap_array<u8>(usize(9)) { None => { return unit; }, Some(big) => { "+REP+" } }; let s = array_span(t@data); store(element(s, usize(8)), u8(1));")+CALL,
 "in loop": F("loop (i = usize(1)) { if (i >= usize(6)) { break unit; } else { unit }; match try_heap_array<u8>(i) { None => { break unit; }, Some(big) => { "+REP+" } }; continue(i + usize(1)); }; let n = len(array_span(t@data)); assert(n == usize(5));")+CALL,
 "one arm": F("if (c) { "+NEW%("2",REP)+" } else { unit }; let n = len(array_span(t@data)); if (c) { assert(n == usize(2)); } else { assert(n == usize(8)); }",args=", c: bool")+wrap("loan_write(t) { |w| f(w, false) }; loan_write(t) { |w| f(w, true) };"),
 "swap two texts": H+"fn f(a: ref<write,Text>, b: ref<write,Text>) -> unit { "+NEW%("1","let x = replace(a@data, big); let y = replace(b@data, x); let z = replace(a@data, y); release_heap(z);")+" }\n"+wrap("match try_heap_array<u8>(usize(4)) { None => { unit }, Some(c) => { let u = Text { data: c, used: usize(0) }; loan_write(t) { |w| loan_write(u) { |v| f(w, v) } }; let n = loan_read(t) { |r| len(array_span(r@data)) }; let m = loan_read(u) { |r| len(array_span(r@data)) }; assert(n == usize(4)); assert(m == usize(8)); end_text(u) } };"),
 "same twice": H+"fn f(a: ref<write,Text>, b: ref<write,Text>) -> unit { "+NEW%("1","let x = replace(a@data, big); let y = replace(b@data, x); release_heap(y);")+" }\n"+wrap("loan_write(t) { |w| f(w, w) }; let n = loan_read(t) { |r| len(array_span(r@data)) }; assert(n == usize(8));"),
 "ref to place kept": F("let d = t@data; "+NEW%("2","release_heap(replace(d, big));")+"; let n = len(array_span(d)); let m = len(array_span(t@data)); assert(n == m);")+CALL,
 "other span live": H+"fn f(a: ref<write,Text>, b: ref<write,Text>) -> unit { let s = array_span(b@data); if (len(s) == usize(0)) { return unit; } else { unit }; "+NEW%("1","release_heap(replace(a@data, big));")+"; store(element(s, usize(0)), u8(7)); }\n"+wrap("match try_heap_array<u8>(usize(4)) { None => { unit }, Some(c) => { let u = Text { data: c, used: usize(0) }; loan_write(t) { |w| loan_write(u) { |v| f(w, v) } }; end_text(u) } };"),
 "put back": F(NEW%("2","let old = replace(t@data, big); let small = replace(t@data, old); release_heap(small);")+"; let n = len(array_span(t@data)); assert(n == usize(8));")+CALL,
 "result old": H+"fn f(t: ref<write,Text>, v: HeapArray<u8>) -> HeapArray<u8> { replace(t@data, v) }\n"+wrap("match try_heap_array<u8>(usize(4)) { None => { unit }, Some(c) => { let o = loan_write(t) { |w| f(w, c) }; let n = loan_read(o) { |r| len(array_span(r)) }; assert(n == usize(8)); release_heap(o) } };"),
 "either": F(NEW%("2","let old = if (c) { replace(t@data, big) } else { big }; release_heap(old);"),args=", c: bool")+wrap("loan_write(t) { |w| f(w, false) }; loan_write(t) { |w| f(w, true) };"),
 "wide": "struct W { a: HeapArray<u32>, b: HeapArray<u32> }\nfn f(w: ref<write,W>) -> unit { match try_heap_array<u32>(usize(3)) { None => { unit }, Some(n) => { let s = array_span(w@b); if (len(s) > usize(1)) { store(element(s, usize(1)), u32(9)); } else { unit }; release_heap(replace(w@a, n)); if (len(s) > usize(1)) { let x = read(element(s, usize(1))); assert(x == u32(9)); } else { unit }; } } }\nfn main() -> unit { match try_heap_array<u32>(usize(1)) { None => { unit }, Some(x) => { match try_heap_array<u32>(usize(2)) { None => { release_heap(x) }, Some(y) => { let w = W { a: x, b: y }; loan_write(w) { |p| f(p) }; let W { a, b } = w; let k = loan_read(a) { |r| len(array_span(r)) }; assert(k == usize(3)); release_heap(a); release_heap(b) } } } } }",
}
U="HEAP-ARRAY-IN-USE"
bad={
 "span live": (F("let s = array_span(t@data); "+NEW%("2",REP))+CALL,U),
 "ref live": (F("let s = element(array_span(t@data), i); "+NEW%("2",REP),args=", i: usize").replace("{ let s","{ let n = len(array_span(t@data)); if (i >= n) { return unit; } else { unit }; let s")+wrap("loan_write(t) { |w| f(w, usize(1)) };"),U),
 "sub live": (F("let s = subspan(array_span(t@data), usize(0), usize(0)); "+NEW%("2",REP))+CALL,U),
 "used after": (F("let s = array_span(t@data); "+NEW%("2",REP)+"; if (len(s) > usize(0)) { store(element(s, usize(0)), u8(1)); } else { unit }")+CALL,U),
 "alias": (H+"fn f(a: ref<write,Text>, b: ref<write,Text>) -> unit { let s = array_span(b@data); if (len(s) == usize(0)) { return unit; } else { unit }; "+NEW%("1","release_heap(replace(a@data, big));")+"; store(element(s, usize(0)), u8(7)); }\n"+wrap("loan_write(t) { |w| f(w, w) };"),U),
 "first read": (H+"fn f(a: ref<write,Text>, s: span<read,u8>) -> unit { "+NEW%("1","release_heap(replace(a@data, big));")+"; if (len(s) == usize(0)) { return unit; } else { unit }; let x = read(element(s, usize(0))); }\n"+wrap("loan_write(t) { |w| f(w, array_span(w@data)) };"),U),
 "element ref arg": (H+"fn f(a: ref<write,Text>, s: ref<write,u8>) -> unit { "+NEW%("1","release_heap(replace(a@data, big));")+"; store(s, u8(1)); }\n"+wrap("loan_write(t) { |w| f(w, element(array_span(w@data), usize(0))) };"),U),
 "arg order": (F("let x = read(element(array_span(t@data), { let ok = grow(t, usize(2)); usize(0) }));")+CALL,None),
 "arg order 2": (H+"fn g(s: span<read,u8>, b: bool) -> unit { unit }\n"+"fn f(t: ref<write,Text>) -> unit { g(array_span(t@data), grow(t, usize(2))) }\n"+CALL,U),
 "caller span": (F("let s = array_span(t@data); let ok = grow(t, usize(2)); let n = len(s);")+CALL,U),
 "caller span two": (H+"fn h(t: ref<write,Text>) -> bool { grow(t, usize(1)) }\nfn f(t: ref<write,Text>) -> unit { let s = array_span(t@data); let ok = h(t); let n = len(s); }\n"+CALL,U),
 "old length": (F("if (len(array_span(t@data)) < usize(8)) { return unit; } else { unit }; "+NEW%("2",REP)+"; let s = array_span(t@data); store(element(s, usize(7)), u8(1));")+CALL,"SPAN-ELEMENT-BOUNDS"),
 "old length call": (F("if (len(array_span(t@data)) < usize(8)) { return unit; } else { unit }; let ok = grow(t, usize(2)); let s = array_span(t@data); store(element(s, usize(7)), u8(1));")+CALL,"SPAN-ELEMENT-BOUNDS"),
 "old length arm": (F("if (len(array_span(t@data)) < usize(8)) { return unit; } else { unit }; if (c) { let ok = grow(t, usize(2)); } else { unit }; let s = array_span(t@data); store(element(s, usize(7)), u8(1));",args=", c: bool")+wrap("loan_write(t) { |w| f(w, true) };"),"SPAN-ELEMENT-BOUNDS"),
 "old length loop": (F("let n = len(array_span(t@data)); if (n < usize(8)) { return unit; } else { unit }; loop (i = usize(0)) { if (i >= usize(8)) { break unit; } else { unit }; store(element(array_span(t@data), i), u8(1)); let ok = grow(t, usize(1)); continue(i + usize(1)); };")+CALL,"SPAN-ELEMENT-BOUNDS"),
 "loop second round": (F("let n = len(array_span(t@data)); loop (i = usize(0)) { let s = array_span(t@data); if (i >= n) { break unit; } else { unit }; store(element(s, i), u8(1)); if (i == usize(0)) { match try_heap_array<u8>(usize(1)) { None => { unit }, Some(big) => { "+REP+" } } } else { unit }; continue(i + usize(1)); };")+CALL,None),
 "after loop": (F("let n = len(array_span(t@data)); if (n < usize(8)) { return unit; } else { unit }; loop (i = usize(0)) { if (i >= usize(1)) { break unit; } else { unit }; let ok = grow(t, usize(1)); continue(i + usize(1)); }; let s = array_span(t@data); store(element(s, usize(7)), u8(1));")+CALL,"SPAN-ELEMENT-BOUNDS"),
 "alias length": (H+"fn f(a: ref<write,Text>, b: ref<write,Text>) -> unit { let n = len(array_span(b@data)); if (n < usize(8)) { return unit; } else { unit }; let ok = grow(a, usize(1)); let s = array_span(b@data); store(element(s, usize(7)), u8(1)); }\n"+wrap("loan_write(t) { |w| f(w, w) };"),"SPAN-ELEMENT-BOUNDS"),
 "alias length read": (H+"fn f(a: ref<write,Text>, b: ref<read,Text>) -> u8 { let n = len(array_span(b@data)); if (n < usize(8)) { return u8(0); } else { unit }; let ok = grow(a, usize(1)); let s = array_span(b@data); read(element(s, usize(7))) }\n"+wrap("loan_write(t) { |w| let q = f(w, w); };"),"SPAN-ELEMENT-BOUNDS"),
 "leak old": (F(NEW%("2","let old = replace(t@data, big);"))+CALL,None),
 "drop old": (F(NEW%("2","replace(t@data, big);"))+CALL,None),
 "twice": (F(NEW%("2",REP+REP))+CALL,"P3-USE-AFTER-CONSUME"),
 "release after": (F(NEW%("2",REP+"release_heap(big);"))+CALL,"P3-USE-AFTER-CONSUME"),
 "arm leak": (F(NEW%("2","if (c) { "+REP+" } else { unit }"),args=", c: bool")+wrap("loan_write(t) { |w| f(w, true) };"),None),
 "lent v": (F(NEW%("2","loan_write(big) { |b| let s = array_span(b); release_heap(replace(t@data, big)); };"))+CALL,None),
 "self": (F("release_heap(replace(t@data, replace(t@data, big)));",args=", big: HeapArray<u8>").replace("big)));","big)));"),"OK?"),
 "store": (F(NEW%("2","store(t@data, big);"))+CALL,"HEAP-ARRAY-EXCHANGE"),
 "swap": (H+"fn f(a: ref<write,Text>, b: ref<write,Text>) -> unit { swap(a@data, b@data); }\n","HEAP-ARRAY-EXCHANGE"),
 "whole": (H+"fn f(a: ref<write,Text>, b: Text) -> unit { end_text(replace(a, b)) }\n","HEAP-ARRAY-EXCHANGE"),
 "read": (H+"fn f(a: ref<write,Text>) -> unit { release_heap(read(a@data)) }\n","HEAP-ARRAY-EXCHANGE"),
 "read ref": (H+"fn f(a: ref<read,Text>, b: HeapArray<u8>) -> unit { release_heap(replace(a@data, b)) }\n","P3-WRITE-REF-REQUIRED"),
 "type": (F("match try_heap_array<u32>(usize(2)) { None => { unit }, Some(big) => { "+REP+" } }"),"P3-TYPE-MISMATCH"),
 "param ref": ("fn f(a: ref<write,HeapArray<u8>>, b: HeapArray<u8>) -> unit { release_heap(replace(a, b)) }\n",None),
 "option span": (H+"fn g(t: ref<write,Text>, o: Option<span<read,u8>>) -> unit { let ok = grow(t, usize(1)); match o { None => { unit }, Some(s) => { let n = len(s); if (n > usize(0)) { let x = read(element(s, usize(0))); } else { unit } } } }\n"+wrap("loan_write(t) { |w| g(w, Option<span<read,u8>>::Some(array_span(w@data))) };"),U),
 "local span live": ("fn main() -> unit { match try_heap_array<u8>(usize(3)) { None => { unit }, Some(a) => { match try_heap_array<u8>(usize(5)) { None => { release_heap(a) }, Some(b) => { let old = loan_write(a) { |w| let s = array_span(w); let o = replace(w, b); let n = len(s); o }; release_heap(a); release_heap(old) } } } } }",U),
 "outer loan": (F(NEW%("2",REP))+wrap("loan_write(t) { |w| let s = array_span(w@data); f(w); let n = len(s); };"),U),
 "chosen span": (H+"fn f(a: ref<write,Text>, b: ref<write,Text>, c: bool) -> unit { let s = if (c) { array_span(a@data) } else { array_span(b@data) }; let ok = grow(b, usize(1)); let n = len(s); }\n",U),
}
def run(k):
    n,(src,want)=k; p=n.replace(" ","-")+".nl"; open(p,"w").write(src)
    r=subprocess.run([N,"--check",p],capture_output=True,text=True)
    msg=r.stderr.split("\n")[0]
    if want is True:
        if r.returncode: return n,"REFUSED",msg
        c=subprocess.run([N,p],capture_output=True,text=True)
        if c.returncode: return n,"NOC",c.stderr[:300]
        open(p+".c","w").write(c.stdout)
        g=subprocess.run(["gcc-14","-std=c17","-Wall","-Wextra","-Werror","-fsanitize=address,undefined",p+".c","-o",p+".out"],capture_output=True,text=True)
        if g.returncode: return n,"CC",g.stderr[:600]
        x=subprocess.run(["./"+p+".out"],capture_output=True,text=True)
        return n,"ok" if not x.returncode else "RUN",x.stderr[:600]
    code=msg.split("[")[1].split("]")[0] if "[" in msg else ""
    return n,("ACCEPTED" if not r.returncode else "ok" if want in(None,code) else "OTHER"),msg
if __name__=="__main__":
    with ThreadPoolExecutor(3) as p:
        for r in p.map(run,[(k,(v,True)) for k,v in good.items()]+list(bad.items())): print(*r,sep=" | ")
