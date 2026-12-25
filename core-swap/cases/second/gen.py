M="fn main() -> unit {\n%s\n    unit\n}\n"
def w(n,s): open(n+".nl","w").write(s)
def arr(name,vals,t="u8"): return "    let %s = Array<%s,%d>{%s};\n"%(name,t,len(vals),", ".join("%s(%d)"%(t,v) for v in vals))
# 195 gitdir may be NULL. The stored value needs a directory: its length stands for the path that is built.
f='fn store_in(dir: span<read,u8>) -> usize { len(dir) }\n'
m=M%(arr("a",[46,103])+"    let r = loan_read(a) { |x| reply(Option<span<read,u8>>::Some(array_span(x))) };")
w("195.bad",f+"fn reply(gitdir: Option<span<read,u8>>) -> bool {\n    store_in(gitdir);\n    true\n}\n"+m)
w("195.ok",f+"fn reply(gitdir: Option<span<read,u8>>) -> bool {\n    match gitdir {\n        None => { return false; },\n        Some(dir) => { store_in(dir); unit },\n    };\n    true\n}\n"+m)
w("195.esc1",f+"fn reply(gitdir: span<read,u8>) -> bool {\n    store_in(gitdir);\n    true\n}\n"+m.replace("Option<span<read,u8>>::Some(array_span(x))","array_span(x)"))
# 245 the object may be missing. 0 done, 1 go on with this type, 2 error
def t245(b): return "fn peel(kind: Option<u32>, ignore_missing: bool, record_missing: bool) -> u32 {\n%s}\n"%b+M%"    let r = peel(Option<u32>::Some(u32(1)), false, false);"
w("245.bad",t245("    match kind { None => { if (ignore_missing) { return u32(0); } else { unit } }, Some(k) => { unit }, };\n    if (kind == u32(4)) { u32(1) } else { u32(3) }\n"))
w("245.ok",t245("    match kind {\n        None => { if (ignore_missing) { u32(0) } else { if (record_missing) { u32(0) } else { u32(2) } } },\n        Some(k) => { if (k == u32(4)) { u32(1) } else { u32(3) } },\n    }\n"))
# 307
P=[3]; n=5
while len(P)<675:
    if all(n%p for p in P if p*p<=n): P.append(n)
    n+=2
def t307(g,sig="ref<read,Array<i16,675>>",el="array_span(primes)",mk="a"): return "fn past_root(primes: %s, i: usize, t0: u64) -> bool {\n%s    let p = u64(read(element(%s, i + usize(8))));\n    let q = p * p;\n    q > t0\n}\n"%(sig,g,el)
def c307(extra): return '''fn past_root(primes: ref<read,Array<i16,675>>, i: usize, t0: u64) -> bool {
    if (i >= usize(668)) { return true; } else { unit };
%s    let p = i32(read(element(array_span(primes), i + usize(8))));
    let q = p * p;
    if (q < i32(0)) { return false; } else { unit };
    u64(q) > t0
}
'''%extra
mm=M%(arr("a",P,"i16")+"    let r = loan_read(a) { |x| past_root(x, usize(0), u64(9)) };")
w("307.bad",c307("")+mm)
w("307.ok",c307("    let next = i + usize(8);\n    if (usize(668) <= next) { return true; } else { unit };\n")+mm)
w("307.esc1",c307("").replace("ref<read,Array<i16,675>>","span<read,i16>").replace("array_span(primes)","primes")+mm.replace("past_root(x,","past_root(array_span(x),"))
# 187
def c187(op,check): return '''struct Pending { used: usize, column: usize }
fn blank(s: ref<write,Pending>, buf: span<write,u8>, ch: span<read,u8>, width: usize, next_tab: usize, prev_blank: bool) -> u8 {
    let before = read(s@column);
    if (before > usize(9223372036854775807)) { return u8(2); } else { unit };
    if (width > usize(2)) { return u8(2); } else { unit };
    let column = before + width;
    store(s@column, column);
    if (prev_blank) { if (column %s next_tab) { return u8(1); } else { unit } } else { unit };
    let used = read(s@used);
%s    let end = used + len(ch);
    let place = subspan(buf, used, len(ch));
    loop (i = usize(0)) {
        if (i < len(ch)) {
            if (i < len(place)) { store(element(place, i), read(element(ch, i))); continue(i + usize(1)); } else { break unit; }
        } else { break unit; }
    };
    store(s@used, end);
    u8(0)
}
'''%(op,check)+M%(arr("b",[0]*4)+arr("c",[32])+"    let s = Pending { used: usize(0), column: usize(0) };\n    let r = loan_write(s) { |p| loan_write(b) { |x| loan_read(c) { |y| blank(p, array_span(x), array_span(y), usize(1), usize(8), true) } } };")
ck="    if (used > len(buf)) { return u8(3); } else { unit };\n    let room = len(buf) - used;\n    if (len(ch) > room) { return u8(3); } else { unit };\n"
w("187.bad",c187("==","")); w("187.ok",c187(">=","")); w("187.ok_check",c187(">=",ck)); w("187.bad_check",c187("==",ck))
# 269
def c269(n): return '''fn decode(s: span<read,u8>) -> usize {
    if (len(s) == usize(0)) { return usize(0); } else { unit };
    if (read(element(s, usize(0))) < u8(128)) { usize(1) } else { len(s) }
}
fn step(s: span<read,u8>, at: usize, mb_max: usize) -> usize {
    if (at >= len(s)) { return usize(0); } else { unit };
    decode(subspan(s, at, %s))
}
'''%n+M%(arr("a",[97,98])+"    let r = loan_read(a) { |x| step(array_span(x), usize(1), usize(6)) };")
w("269.bad",c269("mb_max")); w("269.ok",c269("len(s) - at"))
# 361: one shared buffer; names are 4 bytes
base='''fn resolve(shared: ref<write,Array<u8,4>>, name: u8) -> unit {
    store(element(array_span(shared), usize(0)), name)
}
fn same(head: span<read,u8>, name: u8) -> bool {
    if (usize(0) < len(head)) { read(element(head, usize(0))) == name } else { false }
}
'''
m361=M%(arr("s",[0]*4)+"    let r = loan_write(s) { |x| is_current(x) };")
w("361.bad",base+'''fn is_current(shared: ref<write,Array<u8,4>>) -> bool {
    resolve(shared, u8(1));
    let head = array_span(shared);
    resolve(shared, u8(2));
    same(head, u8(1))
}
'''+m361)
w("361.ok",base+'''fn is_current(shared: ref<write,Array<u8,4>>) -> bool {
    resolve(shared, u8(1));
    let head = array_span(shared);
    let copy = Array<u8,4>{read(element(head, usize(0))), read(element(head, usize(1))), read(element(head, usize(2))), read(element(head, usize(3)))};
    resolve(shared, u8(2));
    loan_read(copy) { |c| same(array_span(c), u8(1)) }
}
'''+m361)
w("361.bad_result",base+'''fn resolve_name(shared: ref<write,Array<u8,4>>, name: u8) -> span<read,u8> {
    resolve(shared, name);
    array_span(shared)
}
fn is_current(shared: ref<write,Array<u8,4>>) -> bool {
    let head = resolve_name(shared, u8(1));
    resolve(shared, u8(2));
    same(head, u8(1))
}
'''+m361)
# 139 (PR 2511): the wrapped iterator owns its state; ending the wrapper must end it too
b139='''struct Wrapped { state: HeapArray<u8>, open: bool }
struct Debug { iter: Wrapped, traced: bool }
'''
b139='''struct Wrapped { state: HeapArray<u8>, open: bool }
fn close_inner(w: ref<write,Wrapped>) -> unit { store(w@open, false) }
'''
m139='''fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let w = Wrapped { state: b, open: true }; release_debug(w) },
    }
}
'''
w("139.bad",b139+"fn release_debug(iter: Wrapped) -> unit {\n    loan_write(iter) { |r| close_inner(r) };\n    unit\n}\n"+m139)
w("139.ok",b139+"fn release_debug(iter: Wrapped) -> unit {\n    loan_write(iter) { |r| close_inner(r) };\n    let Wrapped { state, open } = iter;\n    release_heap(state)\n}\n"+m139)
w("139.esc1",b139+"fn release_debug(iter: ref<write,Wrapped>) -> unit {\n    close_inner(iter)\n}\n"+m139.replace("release_debug(w)","loan_write(w) { |r| release_debug(r) }"))
# 73: the cache remembers a pack only by its address
b73='''struct Entry { pack: usize, live: bool }
fn cached(e: ref<read,Entry>, pack: usize) -> bool {
    if (read(e@live)) { read(e@pack) == pack } else { false }
}
fn close_pack(e: ref<write,Entry>, pack: usize) -> unit {
%s}
'''
m73=M%"    let e = Entry { pack: usize(8), live: true };\n    loan_write(e) { |x| close_pack(x, usize(8)) };\n    let r = loan_read(e) { |x| cached(x, usize(8)) };"
w("73.bad",b73%"    unit\n"+m73)
w("73.ok",b73%"    if (cached(e, pack)) { store(e@live, false) } else { unit }\n"+m73)
# the way out: say that NULL never comes, or hand only a number to C
w("245.esc1","fn peel(k: u32) -> u32 {\n    if (k == u32(4)) { u32(1) } else { u32(3) }\n}\n"+M%"    let r = peel(u32(1));")
w("269.esc1","fn avail(size: usize, at: usize, mb_max: usize) -> usize {\n    mb_max\n}\n"+M%"    let r = avail(usize(2), usize(1), usize(6));")
