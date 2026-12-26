from lib import *
G=[]
def g(**k): G.append(k)
def rd(var,call): return f"loan_read({var}) {{ |r| let s = array_span(r); {call} }}"
def wr(var,call): return f"loan_write({var}) {{ |w| let s = array_span(w); {call} }}"

# A01
D=d('''
fn byte_sum(s: span<read,u8>) -> m32 {
    loop (i = usize(0), acc = m32(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            continue(i + usize(1), acc + m32(x));
        } else {
            break acc;
        }
    }
}
''')
g(id="A01",name="byte_sum",new="total_octets",d=D,
 relay="fn relay_call(s: span<read,u8>) -> m32 {\n    byte_sum(s)\n}\n",
 small=f"    let a = {arr('u8',[])};\n    let x = {rd('a','CALL(s)')};\n    assert(x == m32(0));\n",
 typ=f"    let a = {arr('u8',[250,251,252,1,0,9])};\n    let x = {rd('a','CALL(s)')};\n    assert(x == m32(763));\n",
 neg=dict(kind="body",sec="25.6",src=D.replace("if (i < len(s)) {","if (i <= len(s)) {").replace("            let x = read(element(s, i));","            let x = read(element(s, i));@@"),
  why="i == len(s) で element の前提 i < len(s) が破れる"),
 export=D.replace("fn byte_sum(s:","export(c) fn byte_sum(nonnull s:"),
 drv='uint8_t a[6]={250,251,252,1,0,9}; CK(byte_sum(a,6)==763u); CK(byte_sum(a,0)==0u); CK(byte_sum(a+3,1)==1u);')

# A02
D=d('''
fn fill_bytes(s: span<write,u8>, x: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), x);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}
''')
T=f"    let a = {arr('u8',[1,2,3,4])};\n    {wr('a','CALL(s, u8(9))')};\n"+expect_elems('a','u8',[9,9,9,9])
g(id="A02",name="fill_bytes",new="paint",d=D,
 relay="fn relay_call(s: span<write,u8>, x: u8) -> unit {\n    fill_bytes(s, x)\n}\n",
 small=f"    let e = {arr('u8',[])};\n    {wr('e','CALL(s, u8(9))')};\n    let a = {arr('u8',[1])};\n    {wr('a','CALL(s, u8(9))')};\n"+expect_elems('a','u8',[9]),
 typ=T,
 neg=dict(kind="caller",sec="25.8/25.11",src=D+main(T.replace(f"    {wr('a','CALL(s, u8(9))')};\n",f"    {rd('a','CALL(s, u8(9))')};@@\n").replace("CALL","fill_bytes")),
  why="span<read,u8> を span<write,u8> の仮引数へ渡している"),
 export=D.replace("fn fill_bytes(s:","export(c) fn fill_bytes(nonnull s:"),
 drv='uint8_t a[5]={1,2,3,4,5}; fill_bytes(a,4,9); CK(a[0]==9&&a[1]==9&&a[2]==9&&a[3]==9&&a[4]==5); fill_bytes(a,0,7); CK(a[0]==9);')

# A03
D=d('''
fn reverse_bytes(s: span<write,u8>) -> unit {
    let n = len(s);
    loop (lo = usize(0), hi = n) {
        if (lo < hi) {
            let last = hi - usize(1);
            if (lo < n && last < n) {
                swap(element(s, lo), element(s, last));
                continue(lo + usize(1), last);
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}
''')
NEG=D.replace("if (lo < n && last < n) {","if (lo < n) {").replace("swap(element(s, lo), element(s, last));","swap(element(s, lo), element(s, hi));@@")
g(id="A03",name="reverse_bytes",new="flip_order",d=D,
 relay="fn relay_call(s: span<write,u8>) -> unit {\n    reverse_bytes(s)\n}\n",
 small=f"    let e = {arr('u8',[])};\n    {wr('e','CALL(s)')};\n    let a = {arr('u8',[7])};\n    {wr('a','CALL(s)')};\n"+expect_elems('a','u8',[7]),
 typ=f"    let a = {arr('u8',[1,2,3,4,5])};\n    {wr('a','CALL(s)')};\n"+expect_elems('a','u8',[5,4,3,2,1]),
 neg=dict(kind="body",sec="25.6",src=NEG,why="最初の回で hi == len(s)。終端の1つ手前を使っていない"),
 export=D.replace("fn reverse_bytes(s:","export(c) fn reverse_bytes(nonnull s:"),
 drv='uint8_t a[5]={1,2,3,4,5}; reverse_bytes(a,5); CK(a[0]==5&&a[1]==4&&a[2]==3&&a[3]==2&&a[4]==1); reverse_bytes(a,2); CK(a[0]==4&&a[1]==5); reverse_bytes(a,0); reverse_bytes(a,1); CK(a[0]==4);')

# A04
D=d('''
fn index_of(s: span<read,u8>, x: u8) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}
''')
def opt(v): return f"    let {v}_at = match {v} {{\n        None => {{ usize(99) }},\n        Some(k) => {{ k }},\n    }};\n"
T=f"    let a = {arr('u8',[4,5,7,7])};\n    let h = {rd('a','CALL(s, u8(7))')};\n{opt('h')}    assert(h_at == usize(2));\n    let m = {rd('a','CALL(s, u8(8))')};\n{opt('m')}    assert(m_at == usize(99));\n"
Tn=f"    let a = {arr('u8',[4,5,7,7])};\n    let h = {rd('a','index_of(s, u8(7))')};\n    let at = match h {{@@\n        Some(k) => {{ k }},\n    }};\n    assert(at == usize(2));\n"
g(id="A04",name="index_of",new="locate",d=D,
 relay="fn relay_call(s: span<read,u8>, x: u8) -> Option<usize> {\n    index_of(s, x)\n}\n",
 small=f"    let a = {arr('u8',[])};\n    let h = {rd('a','CALL(s, u8(7))')};\n{opt('h')}    assert(h_at == usize(99));\n    let b = {arr('u8',[7])};\n    let q = {rd('b','CALL(s, u8(7))')};\n{opt('q')}    assert(q_at == usize(0));\n",
 typ=T,neg=dict(kind="caller",sec="26.11",src=D+main(Tn),why="Option の match に None の腕がない"),export=None)

# A05
D=d('''
struct Range { start: usize, count: usize }

fn range_fits(r: Range, total: usize) -> bool {
    let start = r@start;
    let count = r@count;
    if (start <= total) {
        let room = total - start;
        count <= room
    } else {
        false
    }
}
''')
g(id="A05",name="range_fits",new="window_ok",d=D,
 relay="fn relay_call(r: Range, total: usize) -> bool {\n    range_fits(r, total)\n}\n",
 small="    let p = CALL(Range { start: usize(0), count: usize(0) }, usize(0));\n"+is_true("p")+"    let q = CALL(Range { start: usize(0), count: usize(1) }, usize(0));\n"+is_false("q"),
 typ="    let w = Range { start: usize(3), count: usize(4) };\n    let p = CALL(w, usize(7));\n"+is_true("p")+"    let q = CALL(w, usize(6));\n"+is_false("q")+"    let z = CALL(w, usize(2));\n"+is_false("z"),
 neg=dict(kind="body",sec="5.2",src=d('''
struct Range { start: usize, count: usize }

fn range_fits(r: Range, total: usize) -> bool {
    let start = r@start;
    let count = r@count;
    let room = total - start;@@
    count <= room
}
'''),why="start <= total を確かめずに usize の引き算をしている"),export=None)

# A06
D=d('''
struct Stats { count: u32, peak: u32 }

fn record(st: ref<write,Stats>, v: u32) -> unit {
    let c = read(st@count);
    if (c < u32(4294967295)) {
        store(st@count, c + u32(1));
    } else {
    };
    let p = read(st@peak);
    if (p < v) {
        store(st@peak, v);
    } else {
    };
    unit
}
''')
def st(vals,c,p,loan="loan_write",bad=""):
    s="    let t = Stats { count: u32(0), peak: u32(0) };\n"
    for v in vals: s+=f"    {loan}(t) {{ |w| CALL(w, u32({v})) }};{bad}\n"
    return s+f"    let c = t@count;\n    let p = t@peak;\n    assert(c == u32({c}));\n    assert(p == u32({p}));\n"
g(id="A06",name="record",new="note_sample",d=D,mark="Copy 積への ref<write,S> の仮引数は、§18.1a（字句の貸出で得た実 ref を受け取れる）と §17.1（仮引数 r@label）から許されると読んだ。§34.6 の「一般の ref formal は Deferred」と読み合わせる必要がある",
 relay="fn relay_call(st: ref<write,Stats>, v: u32) -> unit {\n    record(st, v)\n}\n",
 small=st([0],1,0),typ=st([5,9,3],3,9),
 neg=dict(kind="caller",sec="11.4",src=D+main(st([5],1,5,"loan_read","@@").replace("CALL","record")),why="ref<read,Stats> を ref<write,Stats> の仮引数へ渡している"),export=None)

# A07
D=d('''
struct Stack { cells: HeapArray<u32>, depth: usize }

fn stack_push(st: ref<write,Stack>, v: u32) -> bool {
    let cells = array_span(st@cells);
    let at = read(st@depth);
    if (at < len(cells)) {
        store(element(cells, at), v);
        store(st@depth, at + usize(1));
        true
    } else {
        false
    }
}

fn end_stack(st: Stack) -> unit {
    let Stack { cells, depth } = st;
    release_heap(cells)
}
''')
def hp(cap,n_ok,n_all,tail="            end_stack(t)\n"):
    s=f"fn main() -> unit {{\n    match try_heap_array<u32>(usize({cap})) {{\n        None => {{ unit }},\n        Some(b) => {{\n            let t = Stack {{ cells: b, depth: usize(0) }};\n"
    for i in range(n_all):
        s+=f"            let p{i} = loan_write(t) {{ |w| CALL(w, u32({10+i})) }};\n"
        s+="".join("        "+l+"\n" for l in (is_true if i<n_ok else is_false)(f"p{i}").splitlines())
    return s+f"            let d = t@depth;\n            assert(d == usize({n_ok}));\n{tail}        }},\n    }}\n}}\n"
g(id="A07",name="stack_push",new="put_top",d=D,rawmain=True,
 relay="fn relay_call(st: ref<write,Stack>, v: u32) -> bool {\n    stack_push(st, v)\n}\n",
 small=hp(0,0,1),typ=hp(3,3,4),
 neg=dict(kind="caller",sec="27.2/3.2c",src=D+hp(3,1,1,"            end_stack(t);\n            end_stack(t)@@\n").replace("CALL","stack_push"),why="消費した持ち主をもう一度使っている"),export=None)

# A08
D=d('''
fn drain_total(b: HeapArray<u16>) -> m32 {
    let total = loan_read(b) { |r|
        let s = array_span(r);
        loop (i = usize(0), acc = m32(0)) {
            if (i < len(s)) {
                let x = read(element(s, i));
                continue(i + usize(1), acc + m32(x));
            } else {
                break acc;
            }
        }
    };
    release_heap(b);
    total
}
''')
def hd(cap,fill,want):
    s=f"fn main() -> unit {{\n    match try_heap_array<u16>(usize({cap})) {{\n        None => {{ unit }},\n        Some(b) => {{\n"
    if fill: s+="            loan_write(b) { |w|\n                let s = array_span(w);\n                if (usize(0) < len(s) && usize(1) < len(s)) {\n                    store(element(s, usize(0)), u16(65535));\n                    store(element(s, usize(1)), u16(700));\n                } else {\n                }\n            };\n"
    return s+f"            let x = CALL(b);\n            assert(x == m32({want}));\n            unit\n        }},\n    }}\n}}\n"
g(id="A08",name="drain_total",new="sum_then_free",d=D,rawmain=True,
 relay="fn relay_call(b: HeapArray<u16>) -> m32 {\n    drain_total(b)\n}\n",
 small=hd(0,False,0),typ=hd(5,True,66235),
 neg=dict(kind="body",sec="13.7/3.2c",src=D.replace("                break acc;\n","                break acc;\n").replace("        let s = array_span(r);\n","        let s = array_span(r);\n        release_heap(b);@@\n").replace("    release_heap(b);\n    total","    total"),why="貸出の中で、借りている持ち主を解放している"),export=None)

# A09
D=d('''
fn copy_prefix(dst: span<write,u8>, src: span<read,u8>) -> usize {
    let room = len(dst);
    let want = len(src);
    if (want <= room) {
        copy_elements(subspan(dst, usize(0), want), src);
        want
    } else {
        copy_elements(dst, subspan(src, usize(0), room));
        room
    }
}
''')
def cp(a,b,n,res): return f"    let a = {arr('u8',a)};\n    let b = {arr('u8',b)};\n    let n = loan_write(a) {{ |w| loan_read(b) {{ |r| CALL(array_span(w), array_span(r)) }} }};\n    assert(n == usize({n}));\n"+expect_elems('a','u8',res)
g(id="A09",name="copy_prefix",new="take_front",d=D,
 relay="fn relay_call(dst: span<write,u8>, src: span<read,u8>) -> usize {\n    copy_prefix(dst, src)\n}\n",
 small=cp([1],[],0,[1]),typ=cp([1,2,3],[7,8],2,[7,8,3])+cp([1,2],[4,5,6],2,[4,5]).replace("let a =","let c =").replace("let b =","let e =").replace("let n =","let m =").replace("assert(n","assert(m").replace("loan_write(a)","loan_write(c)").replace("loan_read(b)","loan_read(e)").replace("loan_read(a)","loan_read(c)").replace("a0","c0").replace("a1","c1"),
 neg=dict(kind="body",sec="25.6a",src=D.replace("copy_elements(subspan(dst, usize(0), want), src);","copy_elements(dst, src);@@"),why="want < room の時に長さが等しくない"),
 export=D.replace("fn copy_prefix(dst:","export(c) fn copy_prefix(nonnull dst:").replace(", src: span",", nonnull src: span"),
 drv='uint8_t a[3]={1,2,3}; const uint8_t b[4]={7,8,9,10}; CK(copy_prefix(a,3,b,2)==2&&a[0]==7&&a[1]==8&&a[2]==3); CK(copy_prefix(a,3,b,4)==3&&a[2]==9); CK(copy_prefix(a,3,b,0)==0); uint8_t o[4]={1,2,3,4}; CK(copy_prefix(o+1,3,o,3)==3&&o[0]==1&&o[1]==1&&o[2]==2&&o[3]==3);')

# A10
D=d('''
fn rotate_left_one(s: span<write,u32>) -> unit {
    let n = len(s);
    if (usize(0) < n) {
        let first = read(element(s, usize(0)));
        let last = loop (prev = usize(0), i = usize(1)) {
            if (i < n && prev < n) {
                let v = read(element(s, i));
                store(element(s, prev), v);
                continue(i, i + usize(1));
            } else {
                break prev;
            }
        };
        if (last < n) {
            store(element(s, last), first);
        } else {
        };
        unit
    } else {
        unit
    }
}
''')
NEG=d('''
fn rotate_left_one(s: span<write,u32>) -> unit {
    let n = len(s);
    let first = read(element(s, usize(0)));@@
    let last = loop (prev = usize(0), i = usize(1)) {
        if (i < n && prev < n) {
            let v = read(element(s, i));
            store(element(s, prev), v);
            continue(i, i + usize(1));
        } else {
            break prev;
        }
    };
    if (last < n) {
        store(element(s, last), first);
    } else {
    };
    unit
}
''')
g(id="A10",name="rotate_left_one",new="shift_front_to_back",d=D,
 relay="fn relay_call(s: span<write,u32>) -> unit {\n    rotate_left_one(s)\n}\n",
 small=f"    let e = {arr('u32',[])};\n    {wr('e','CALL(s)')};\n    let a = {arr('u32',[7])};\n    {wr('a','CALL(s)')};\n"+expect_elems('a','u32',[7]),
 typ=f"    let a = {arr('u32',[1,2,3,4])};\n    {wr('a','CALL(s)')};\n"+expect_elems('a','u32',[2,3,4,1]),
 neg=dict(kind="body",sec="25.6",src=NEG,why="長さ0の範囲で先頭を読む"),
 export=D.replace("fn rotate_left_one(s:","export(c) fn rotate_left_one(nonnull s:"),
 drv='uint32_t a[4]={1,2,3,4}; rotate_left_one(a,4); CK(a[0]==2&&a[1]==3&&a[2]==4&&a[3]==1); rotate_left_one(a,1); CK(a[0]==2); rotate_left_one(a,0); CK(a[0]==2);')

# A11
D=d('''
fn count_matches(s: Option<span<read,u8>>, x: u8) -> usize {
    match s {
        None => { usize(0) },
        Some(t) => {
            let n = len(t);
            loop (i = usize(0), c = usize(0)) {
                if (i < n) {
                    if (read(element(t, i)) == x && c < n) {
                        continue(i + usize(1), c + usize(1));
                    } else {
                        continue(i + usize(1), c);
                    }
                } else {
                    break c;
                }
            }
        },
    }
}
''')
S="Option<span<read,u8>>::Some(s)"
T=f"    let a = {arr('u8',[3,1,3,3,2])};\n    let x = {rd('a',f'CALL({S}, u8(3))')};\n    assert(x == usize(3));\n    let y = {rd('a',f'CALL({S}, u8(4))')};\n    assert(y == usize(0));\n"
g(id="A11",name="count_matches",new="how_many",d=D,
 relay="fn relay_call(s: Option<span<read,u8>>, x: u8) -> usize {\n    count_matches(s, x)\n}\n",
 small=f"    let x = CALL(Option<span<read,u8>>::None, u8(3));\n    assert(x == usize(0));\n    let a = {arr('u8',[])};\n    let y = {rd('a',f'CALL({S}, u8(3))')};\n    assert(y == usize(0));\n",
 typ=T,
 neg=dict(kind="caller",sec="25.11/18.2",src=D+main(f"    let a = {arr('u8',[3,1,3])};\n    let x = {rd('a','count_matches(s, u8(3))')};@@\n    assert(x == usize(2));\n"),why="Option<span<read,u8>> の仮引数へ裸の span を渡している"),
 export=D.replace("fn count_matches(","export(c) fn count_matches("),
 drv='const uint8_t a[5]={3,1,3,3,2}; CK(count_matches(a,5,3)==3); CK(count_matches(a,5,4)==0); CK(count_matches(a,0,3)==0); CK(count_matches(NULL,0,3)==0); CK(count_matches(NULL,5,3)==0);')

# A12
D=d('''
fn tally(s: span<read,u8>, hist: ref<write,Array<u32,4>>) -> unit {
    let h = array_span(hist);
    loop (i = usize(0)) {
        if (i < len(s)) {
            let k = usize(read(element(s, i)) % u8(4));
            if (k < len(h)) {
                let c = read(element(h, k));
                if (c < u32(4294967295)) {
                    store(element(h, k), c + u32(1));
                } else {
                };
                continue(i + usize(1));
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}
''')
def ty(a,res,h='u32(0), u32(0), u32(0), u32(0)',n=4,bad=''): return f"    let a = {arr('u8',a)};\n    let h = Array<u32,{n}>{{{h}}};\n    loan_read(a) {{ |r| loan_write(h) {{ |w| CALL(array_span(r), w) }} }};{bad}\n"+expect_elems('h','u32',res)
g(id="A12",name="tally",new="bucketize",d=D,
 relay="fn relay_call(s: span<read,u8>, hist: ref<write,Array<u32,4>>) -> unit {\n    tally(s, hist)\n}\n",
 small=ty([],[0,0,0,0]),typ=ty([0,4,5,3,8,255],[3,1,0,2]),
 neg=dict(kind="caller",sec="18.2/25.2b",src=D+main(ty([0,4],[2,0,0],'u32(0), u32(0), u32(0)',3,'@@').replace("CALL","tally")),why="長さ3の Array の ref を長さ4の仮引数へ渡している"),
 export=D.replace("fn tally(s:","export(c) fn tally(nonnull s:").replace(", hist:",", nonnull hist:"),
 drv='const uint8_t a[6]={0,4,5,3,8,255}; uint32_t h[4]={0,0,0,UINT32_MAX-1u}; tally(a,6,h); CK(h[0]==3&&h[1]==1&&h[2]==0&&h[3]==UINT32_MAX); tally(a,0,h); CK(h[0]==3);')

# A13
D=d('''
fn max_sample(s: span<read,i32>, out: ref<write,i32>) -> bool {
    let n = len(s);
    if (usize(0) < n) {
        let first = read(element(s, usize(0)));
        let best = loop (i = usize(1), m = first) {
            if (i < n) {
                let v = read(element(s, i));
                if (v > m) {
                    continue(i + usize(1), v);
                } else {
                    continue(i + usize(1), m);
                }
            } else {
                break m;
            }
        };
        store(out, best);
        true
    } else {
        false
    }
}
''')
def mx(a,ok,v,sfx=''): return f"    let a{sfx} = {arr('i32',a)};\n    let best{sfx} = i32(-1);\n    let ok{sfx} = loan_read(a{sfx}) {{ |r| loan_write(best{sfx}) {{ |w| CALL(array_span(r), w) }} }};\n"+(is_true if ok else is_false)(f"ok{sfx}")+f"    let v{sfx} = loan_read(best{sfx}) {{ |r| read(r) }};\n    assert(v{sfx} == i32({v}));\n"
g(id="A13",name="max_sample",new="loudest",d=D,
 relay="fn relay_call(s: span<read,i32>, out: ref<write,i32>) -> bool {\n    max_sample(s, out)\n}\n",
 small=mx([],False,-1)+mx([-8],True,-8,'q'),typ=mx([-5,3,-2147483648,3,2],True,3),
 neg=dict(kind="body",sec="17.4",src=D.replace("out: ref<write,i32>","out: ref<read,i32>").replace("        store(out, best);","        store(out, best);@@"),why="read の ref へ store している"),
 export=D.replace("fn max_sample(s:","export(c) fn max_sample(nonnull s:").replace(", out:",", nonnull out:"),
 drv='const int32_t a[4]={-5,3,INT32_MIN,2}; int32_t o=-1; CK(!max_sample(a,0,&o)&&o==-1); CK(max_sample(a,4,&o)&&o==3); CK(max_sample(a+2,1,&o)&&o==INT32_MIN);')

# A14
D=d('''
fn scale_clamped(x: u32, num: u32, den: u32) -> u32 {
    let wide = u64(x) * u64(num);
    let by = u64(den);
    if (by == u64(0)) {
        u32(0)
    } else {
        let q = wide / by;
        if (q <= u64(4294967295)) {
            u32(q)
        } else {
            u32(4294967295)
        }
    }
}
''')
def sc(cs): return "".join(f"    let r{i} = CALL(u32({a}), u32({b}), u32({c}));\n    assert(r{i} == u32({r}));\n" for i,(a,b,c,r) in enumerate(cs))
g(id="A14",name="scale_clamped",new="mul_div",d=D,
 relay="fn relay_call(x: u32, num: u32, den: u32) -> u32 {\n    scale_clamped(x, num, den)\n}\n",
 small=sc([(0,1,1,0),(1,1,1,1)]),typ=sc([(1000,3,7,428),(4000000000,2,1,4294967295),(5,5,0,0),(4294967295,4294967295,4294967295,4294967295)]),
 neg=dict(kind="body",sec="5.4",src=d('''
fn scale_clamped(x: u32, num: u32, den: u32) -> u32 {
    let wide = u64(x) * u64(num);
    let by = u64(den);
    let q = wide / by;@@
    if (q <= u64(4294967295)) {
        u32(q)
    } else {
        u32(4294967295)
    }
}
'''),why="den が0の時を除いていない"),
 export="export(c) "+D,
 drv='CK(scale_clamped(1000,3,7)==428); CK(scale_clamped(4000000000u,2,1)==UINT32_MAX); CK(scale_clamped(5,5,0)==0); CK(scale_clamped(0,1,1)==0);')
