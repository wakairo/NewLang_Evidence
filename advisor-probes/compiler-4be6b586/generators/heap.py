# ordinary C programs with malloc'd buffers, in Pank. (ok source, [(old,new) -> BAD])
import sys,os
D='/tmp/w/heap/'
def M(b): return "fn main() -> unit {\n"+b+"\n unit }\n"
def T(n,e,l,u=""): return f"let {n} = match try_heap_array<{e}>({l}) {{ None => {{ {u}return unit; }}, Some(g) => {{ g }}, }};\n"
P={}
P['dup']=("""fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn dup(s: span<read,u8>) -> Option<HeapArray<u8>> { match try_heap_array<u8>(len(s)) { None => { Option<HeapArray<u8>>::None }, Some(b) => { loan_write(b) { |w| copy(array_span(w), s) }; Option<HeapArray<u8>>::Some(b) }, } }
"""+M("""let a = Array<u8,3>{u8(7), u8(8), u8(9)};
let r = loan_read(a) { |x| dup(array_span(x)) };
match r { None => { unit }, Some(b) => { let v = loan_read(b) { |x| let s = array_span(x); if (usize(2) < len(s)) { read(element(s, usize(2))) } else { u8(0) } }; assert(v == u8(9)); release_heap(b) }, };"""),
 [("release_heap(b) }","unit }"),("Option<HeapArray<u8>>::Some(b) }, }","release_heap(b); Option<HeapArray<u8>>::Some(b) }, }")])
P['concat']=("""fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn concat(a: span<read,u8>, b: span<read,u8>) -> Option<HeapArray<u8>> { let n = len(a); let m = len(b); if (n > usize(1000000)) { return Option<HeapArray<u8>>::None; } else { unit }; if (m > usize(1000000)) { return Option<HeapArray<u8>>::None; } else { unit }; let t = n + m;
 match try_heap_array<u8>(t) { None => { Option<HeapArray<u8>>::None }, Some(o) => { loan_write(o) { |w| let d = array_span(w); copy(subspan(d, usize(0), n), a); copy(subspan(d, n, m), b) }; Option<HeapArray<u8>>::Some(o) }, } }
"""+M("""let a = Array<u8,3>{u8(7), u8(8), u8(9)}; let c = Array<u8,2>{u8(1), u8(2)};
let r = loan_read(a) { |x| loan_read(c) { |y| concat(array_span(x), array_span(y)) } };
match r { None => { unit }, Some(b) => { let v = loan_read(b) { |x| let s = array_span(x); if (usize(4) < len(s)) { read(element(s, usize(4))) } else { u8(0) } }; assert(v == u8(2)); release_heap(b) }, };"""),
 [("subspan(d, n, m)","subspan(d, m, n + usize(1))"),("try_heap_array<u8>(t)","try_heap_array<u8>(n)")])
P['prefixsum']=("""fn sums(d: span<write,u32>, s: span<read,u8>) -> unit { loop (i = usize(0), t = u32(0)) { if (i < len(s)) { if (i < len(d)) { let low = t % u32(1000000); let u = low + u32(read(element(s, i))); store(element(d, i), u); continue(i + usize(1), u); } else { return unit; } } else { return unit; } } }
"""+M("""let a = Array<u8,3>{u8(7), u8(8), u8(9)};
"""+T('b','u32','usize(3)')+"""loan_write(b) { |w| loan_read(a) { |r| sums(array_span(w), array_span(r)) } };
let v = loan_read(b) { |x| read(element(array_span(x), usize(2))) }; assert(v == u32(24)); release_heap(b);"""),
 [("usize(2))) }; assert","usize(3))) }; assert"),("|x| read(element(array_span(x), usize(2)))","|x| release_heap(b); read(element(array_span(x), usize(2)))")])
P['histogram']=("""fn hist(h: span<write,u32>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { let k = usize(read(element(s, i))); if (k < len(h)) { let c = read(element(h, k)); if (c < u32(4000000)) { store(element(h, k), c + u32(1)) } else { unit } } else { unit }; continue(i + usize(1)); } else { return unit; } } }
"""+M("""let a = Array<u8,4>{u8(7), u8(8), u8(7), u8(200)};
"""+T('b','u32','usize(256)')+"""loan_write(b) { |w| loan_read(a) { |r| hist(array_span(w), array_span(r)) } };
let v = loan_read(b) { |x| read(element(array_span(x), usize(7))) }; assert(v == u32(2)); release_heap(b);"""),[("if (k < len(h))","if (k < len(s))")])
P['hist_exact']=("""fn hist(h: span<write,u32>, s: span<read,u8>) -> unit { if (len(h) != usize(256)) { return unit; } else { unit }; loop (i = usize(0)) { if (i < len(s)) { let k = usize(read(element(s, i))); let c = read(element(h, k)); if (c < u32(4000000)) { store(element(h, k), c + u32(1)) } else { unit }; continue(i + usize(1)); } else { return unit; } } }
"""+M("""let a = Array<u8,4>{u8(7), u8(8), u8(7), u8(200)};
"""+T('b','u32','usize(256)')+"""loan_write(b) { |w| loan_read(a) { |r| hist(array_span(w), array_span(r)) } };
let v = loan_read(b) { |x| read(element(array_span(x), usize(7))) }; assert(v == u32(2)); release_heap(b);"""),[("len(h) != usize(256)","len(h) != usize(255)")])
P['ring']=("""struct Ring { buf: HeapArray<u8>, head: usize, count: usize }
fn push(q: ref<write,Ring>, x: u8) -> bool { let s = array_span(q@buf); let cap = len(s); let n = read(q@count); let h = read(q@head); if (n >= cap) { return false; } else { unit }; if (h >= cap) { return false; } else { unit }; let room = cap - h; let at = if (n < room) { h + n } else { n - room }; if (at < cap) { store(element(s, at), x) } else { unit }; store(q@count, n + usize(1)); true }
fn pop(q: ref<write,Ring>) -> Option<u8> { let s = array_span(q@buf); let n = read(q@count); let h = read(q@head); if (n == usize(0)) { return Option<u8>::None; } else { unit }; if (h >= len(s)) { return Option<u8>::None; } else { unit }; let v = read(element(s, h)); let k = h + usize(1); store(q@head, if (k == len(s)) { usize(0) } else { k }); store(q@count, n - usize(1)); Option<u8>::Some(v) }
"""+M(T('b','u8','usize(3)')+"""let q = Ring { buf: b, head: usize(0), count: usize(0) };
let x = loan_write(q) { |w| push(w, u8(5)) }; let y = loan_write(q) { |w| push(w, u8(6)) };
let z = loan_write(q) { |w| pop(w) }; let v = match z { None => { u8(0) }, Some(k) => { k }, }; assert(v == u8(5));
let Ring { buf, head, count } = q; release_heap(buf);"""),[("if (h >= len(s))","if (h > len(s))"),("release_heap(buf);","unit;"),("store(q@count, n - usize(1))","store(q@count, n - usize(2))")])
P['stack']=("""struct Stack { buf: HeapArray<u32>, n: usize }
fn push(q: ref<write,Stack>, x: u32) -> bool { let s = array_span(q@buf); let n = read(q@n); if (n < len(s)) { store(element(s, n), x); store(q@n, n + usize(1)); true } else { false } }
fn pop(q: ref<write,Stack>) -> Option<u32> { let s = array_span(q@buf); let n = read(q@n); if (n == usize(0)) { return Option<u32>::None; } else { unit }; let k = n - usize(1); if (k < len(s)) { store(q@n, k); Option<u32>::Some(read(element(s, k))) } else { Option<u32>::None } }
"""+M(T('b','u32','usize(3)')+"""let q = Stack { buf: b, n: usize(0) };
let x = loan_write(q) { |w| push(w, u32(5)) }; let y = loan_write(q) { |w| push(w, u32(6)) };
let z = loan_write(q) { |w| pop(w) }; let v = match z { None => { u32(0) }, Some(k) => { k }, }; assert(v == u32(6));
let Stack { buf, n } = q; release_heap(buf);"""),[("if (k < len(s))","if (n < usize(9))"),("let k = n - usize(1);","let k = n;")])
P['grow_by_copy']=("""struct Vec { buf: HeapArray<u8>, n: usize }
fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn grow(v: Vec, m: usize) -> Vec { match try_heap_array<u8>(m) { None => { v }, Some(b) => { let Vec { buf, n } = v; loan_write(b) { |w| loan_read(buf) { |r| copy(array_span(w), array_span(r)) } }; release_heap(buf); Vec { buf: b, n: n } }, } }
"""+M(T('b','u8','usize(2)')+"""loan_write(b) { |w| store(element(array_span(w), usize(1)), u8(4)) };
let v = Vec { buf: b, n: usize(2) }; let g = grow(v, usize(8));
let Vec { buf, n } = g; let x = loan_read(buf) { |r| let s = array_span(r); if (usize(1) < len(s)) { read(element(s, usize(1))) } else { u8(0) } }; assert(x == u8(4)); release_heap(buf);"""),[("release_heap(buf); Vec","Vec"),("Vec { buf: b, n: n }","release_heap(b); Vec { buf: b, n: n }")])
P['vec_push_grow']=("""struct Vec { buf: HeapArray<u8>, n: usize }
fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn push(v: Vec, x: u8) -> Vec { let at = v@n; let cap = loan_read(v) { |r| len(array_span(r@buf)) };
 if (at < cap) { loan_write(v) { |w| let s = array_span(w@buf); if (at < len(s)) { store(element(s, at), x); store(w@n, at + usize(1)) } else { unit } }; return v; } else { unit };
 if (cap > usize(100000)) { return v; } else { unit };
 let more = cap * usize(2);
 match try_heap_array<u8>(more + usize(1)) { None => { v }, Some(b) => { let Vec { buf, n } = v; loan_write(b) { |w| loan_read(buf) { |r| copy(array_span(w), array_span(r)) } }; release_heap(buf); loan_write(b) { |w| let s = array_span(w); if (n < len(s)) { store(element(s, n), x) } else { unit } }; Vec { buf: b, n: n + usize(1) } }, } }
"""+M(T('b','u8','usize(1)')+"""let v = Vec { buf: b, n: usize(0) }; let v1 = push(v, u8(4)); let v2 = push(v1, u8(5)); let v3 = push(v2, u8(6));
let k = v3@n; assert(k == usize(3)); let Vec { buf, n } = v3; release_heap(buf);"""),[("release_heap(buf); loan_write","loan_write")])
P['vec_push_grow_checked']=(P['vec_push_grow'][0].replace("Vec { buf: b, n: n + usize(1) }","if (n < usize(1000000)) { Vec { buf: b, n: n + usize(1) } } else { Vec { buf: b, n: n } }"),P['vec_push_grow'][1])
P['push_loop']=(P['vec_push_grow_checked'][0].split("fn main")[0]+M(T('b','u8','usize(1)')+"""let v = Vec { buf: b, n: usize(0) }; let e = loop (i = usize(0), a = v) { if (i < usize(5)) { let q = push(a, u8(4)); continue(i + usize(1), q); } else { break a; } };
let Vec { buf, n } = e; release_heap(buf);"""),[])
P['string_field_opt']=("struct Node { name: Option<HeapArray<u8>>, id: u32 }\n"+M("let k = Node { name: Option<HeapArray<u8>>::None, id: u32(1) }; let Node { name, id } = k; match name { None => { unit }, Some(b) => { release_heap(b) }, };"),[])
P['struct_two']=("""struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn make(n: usize, m: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn free2(p: Pair) -> unit { let Pair { a, b } = p; release_heap(a); release_heap(b) }
"""+M(T('a','u8','usize(3)')+T('b','u8','usize(4)','release_heap(a); ')+"let p = Pair { a: a, b: b }; free2(p);"),[("release_heap(a); return unit;","return unit;"),("release_heap(a); release_heap(b) }","release_heap(a); release_heap(a) }")])
P['alloc_struct_opt']=("""struct Buf { d: HeapArray<u8>, n: usize }
fn make(n: usize) -> Option<Buf> { match try_heap_array<u8>(n) { None => { Option<Buf>::None }, Some(b) => { Option<Buf>::Some(Buf { d: b, n: usize(0) }) }, } }
"""+M("match make(usize(4)) { None => { unit }, Some(t) => { let Buf { d, n } = t; release_heap(d) }, };"),[("release_heap(d) }","unit }")])
P['goto_cleanup']=("""fn work(n: usize, m: usize, bad: bool) -> bool { match try_heap_array<u8>(n) { None => { false }, Some(a) => { match try_heap_array<u32>(m) { None => { release_heap(a); false }, Some(b) => { if (bad) { release_heap(b); release_heap(a); return false; } else { unit }; release_heap(b); release_heap(a); true }, } }, } }
"""+M("let r = work(usize(3), usize(4), false); let q = work(usize(3), usize(4), true); assert(if (q) { false } else { true });"),[("release_heap(b); release_heap(a); return false;","release_heap(b); return false;"),("None => { release_heap(a); false }","None => { false }")])
P['matrix']=("""fn at(s: span<read,u32>, w: usize, x: usize, y: usize) -> u32 { if (w > usize(1000)) { return u32(0); } else { unit }; if (y > usize(1000)) { return u32(0); } else { unit }; if (x > usize(1000)) { return u32(0); } else { unit }; let r = y * w; let i = r + x; if (i < len(s)) { read(element(s, i)) } else { u32(0) } }
"""+M(T('b','u32','usize(12)')+"loan_write(b) { |w| store(element(array_span(w), usize(6)), u32(9)) }; let v = loan_read(b) { |r| at(array_span(r), usize(4), usize(2), usize(1)) }; assert(v == u32(9)); release_heap(b);"),[("if (i < len(s))","if (x < w)")])
P['matrix_noredundant']=("""fn fill(s: span<write,u32>, w: usize, h: usize) -> unit { if (w > usize(1000)) { return unit; } else { unit }; if (h > usize(1000)) { return unit; } else { unit }; if (len(s) != w * h) { return unit; } else { unit };
 loop (y = usize(0)) { if (y < h) { let r = y * w; loop (x = usize(0)) { if (x < w) { let i = r + x; store(element(s, i), u32(1)); continue(x + usize(1)); } else { break unit; } }; continue(y + usize(1)); } else { return unit; } } }
"""+M(T('b','u32','usize(12)')+"loan_write(b) { |q| fill(array_span(q), usize(4), usize(3)) }; release_heap(b);"),[("if (y < h)","if (y <= h)")])
P['sieve_inner']=("""fn mark(s: span<write,bool>, p: usize) -> unit { if (p == usize(0)) { return unit; } else { unit }; loop (i = p) { if (i < len(s)) { store(element(s, i), true); if (p > usize(1000000)) { return unit; } else { unit }; if (i > usize(1000000)) { return unit; } else { unit }; continue(i + p); } else { return unit; } } }
"""+M(T('b','bool','usize(30)')+"loan_write(b) { |q| mark(array_span(q), usize(3)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(27))) }; assert(v); release_heap(b);"),[("if (i < len(s))","if (p < len(s))")])
P['sieve_full']=("""fn sieve(s: span<write,bool>) -> unit { loop (p = usize(2)) { if (p < len(s)) { if (p > usize(1000)) { return unit; } else { unit }; let q = p * p; loop (i = q) { if (i < len(s)) { store(element(s, i), true); if (i > usize(1000000)) { break unit; } else { unit }; continue(i + p); } else { break unit; } }; continue(p + usize(1)); } else { return unit; } } }
"""+M(T('b','bool','usize(30)')+"loan_write(b) { |q| sieve(array_span(q)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(27))) }; assert(v); release_heap(b);"),[("if (i < len(s))","if (p < len(s))")])
P['merge']=("""fn merge(d: span<write,u8>, a: span<read,u8>, b: span<read,u8>) -> unit { loop (i = usize(0), j = usize(0), k = usize(0)) { if (k >= len(d)) { return unit; } else { unit };
 if (i < len(a)) { let x = read(element(a, i)); if (j < len(b)) { let y = read(element(b, j)); if (x <= y) { store(element(d, k), x); continue(i + usize(1), j, k + usize(1)); } else { store(element(d, k), y); continue(i, j + usize(1), k + usize(1)); } } else { store(element(d, k), x); continue(i + usize(1), j, k + usize(1)); } } else { if (j < len(b)) { store(element(d, k), read(element(b, j))); continue(i, j + usize(1), k + usize(1)); } else { return unit; } } } }
"""+M("let a = Array<u8,2>{u8(1), u8(5)}; let c = Array<u8,3>{u8(2), u8(3), u8(9)};\n"+T('t','u8','usize(5)')+"loan_write(t) { |w| loan_read(a) { |x| loan_read(c) { |y| merge(array_span(w), array_span(x), array_span(y)) } } }; let v = loan_read(t) { |r| read(element(array_span(r), usize(3))) }; assert(v == u8(5)); release_heap(t);"),[("if (k >= len(d))","if (k > len(d))"),("if (j < len(b)) { let y","if (j <= len(b)) { let y")])
P['readline_scan']=("""fn find(s: span<read,u8>, x: u8) -> Option<usize> { loop (i = usize(0)) { if (i < len(s)) { let v = read(element(s, i)); if (v == x) { return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }
fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn line(s: span<read,u8>) -> Option<HeapArray<u8>> { match find(s, u8(10)) { None => { Option<HeapArray<u8>>::None }, Some(n) => { if (n > len(s)) { return Option<HeapArray<u8>>::None; } else { unit }; match try_heap_array<u8>(n) { None => { Option<HeapArray<u8>>::None }, Some(b) => { loan_write(b) { |w| copy(array_span(w), subspan(s, usize(0), n)) }; Option<HeapArray<u8>>::Some(b) }, } }, } }
"""+M("let a = Array<u8,4>{u8(65), u8(66), u8(10), u8(67)}; let r = loan_read(a) { |x| line(array_span(x)) }; match r { None => { unit }, Some(b) => { let n = loan_read(b) { |x| len(array_span(x)) }; assert(n == usize(2)); release_heap(b) }, };"),[("if (n > len(s))","if (n > usize(9))")])
P['reverse_heap']=("""fn rev(s: span<write,u8>) -> unit { let n = len(s); loop (i = usize(0)) { let h = n / usize(2); if (i < h) { let t = n - usize(1); if (i <= t) { let j = t - i; let x = read(element(s, i)); let y = read(element(s, j)); store(element(s, i), y); store(element(s, j), x); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
"""+M(T('b','u8','usize(5)')+"loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(9)) }; loan_write(b) { |w| rev(array_span(w)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(4))) }; assert(v == u8(9)); release_heap(b);"),[("let j = t - i;","let j = n - i;")])
P['inssort_heap']=(open('/tmp/w/prev/advisor-probes/compiler-077e340f/loops/inssort_recheck_ok.nl').read().split('fn main')[0]+M(T('b','u8','usize(3)')+"loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(9)) }; loan_write(b) { |w| f(array_span(w)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(2))) }; assert(v == u8(9)); release_heap(b);"),[("if (i >= len(d))","if (i > len(d))")])
P['swap_buffers']=("""struct Dbl { front: HeapArray<u8>, back: HeapArray<u8> }
fn flip(d: Dbl) -> Dbl { let Dbl { front, back } = d; Dbl { front: back, back: front } }
"""+M(T('a','u8','usize(3)')+T('b','u8','usize(3)','release_heap(a); ')+"let d = Dbl { front: a, back: b }; let e = flip(d); let Dbl { front, back } = e; release_heap(front); release_heap(back);"),[("Dbl { front: back, back: front } }\n","Dbl { front: back, back: back } }\n")])
P['many_steps']=("""fn step(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { let v = read(element(s, i)); let m = v % u8(100); store(element(d, i), m + u8(1)); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
"""+M(T('a','u8','usize(3)')+T('b','u8','usize(3)','release_heap(a); ')+"""loop (k = usize(0)) { if (k < usize(4)) { loan_write(b) { |w| loan_read(a) { |r| step(array_span(w), array_span(r)) } }; loan_write(a) { |w| loan_read(b) { |r| step(array_span(w), array_span(r)) } }; continue(k + usize(1)); } else { break unit; } };
let v = loan_read(a) { |r| read(element(array_span(r), usize(2))) }; assert(v == u8(8)); release_heap(b); release_heap(a);"""),[("release_heap(b); release_heap(a);","release_heap(b);")])
P['tmp_in_loop']=(M("""loop (k = usize(1)) { if (k < usize(4)) { match try_heap_array<u8>(k) { None => { return unit; }, Some(b) => { loan_write(b) { |w| store(element(array_span(w), usize(0)), u8(1)) }; release_heap(b) }, }; continue(k + usize(1)); } else { break unit; } };"""),[("release_heap(b) }","unit }"),("loop (k = usize(1))","loop (k = usize(0))")])
for n,(s,bs) in P.items():
    open(D+n+'_ok.nl','w').write(s)
    for i,(a,b) in enumerate(bs):
        assert a in s,(n,a); 
        k=s.rfind(a) if n in('ring',) and 'release' in a else s.find(a)
        open(f'{D}{n}_BAD{i}.nl','w').write(s[:k]+b+s[k+len(a):])
print(len(P))
