struct Dyn { buf: HeapArray<u8>, used: usize }
fn addn(out: ref<write,Dyn>, s: span<read,u8>) -> i32 {
    let b = array_span(out@buf); let at = read(out@used); let n = len(s); let cap = len(b);
    if (at > cap) { return i32(27); } else { unit };
    let room = cap - at;
    if (n > room) { return i32(27); } else { unit };
    copy_elements(subspan(b, at, n), s);
    store(out@used, at + n);
    i32(0)
}
fn hexbyte(b: span<write,u8>, c: u8) -> unit { unit }
fn one(out: ref<write,Dyn>, s: span<read,u8>, i: usize) -> i32 {
    let ns = len(s); assert(i < ns);
    let c = read(element(s, i));
    let me = subspan(s, i, usize(1));
    if (c == u8(34) || c == u8(92)) {
        let bs = Array<u8,1>{u8(92)};
        let q = loan_read(bs) { |x| addn(out, array_span(x)) };
        if (q == i32(0)) { addn(out, me) } else { q }
    } else {
        if (c < u8(32) || c == u8(127)) {
            let h = Array<u8,3>{u8(37), u8(0), u8(0)};
            loan_write(h) { |x| hexbyte(subspan(array_span(x), usize(1), usize(2)), c) };
            loan_read(h) { |x| addn(out, array_span(x)) }
        } else { addn(out, me) }
    }
}
fn all(out: ref<write,Dyn>, s: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) { let r = one(out, s, i); if (r == i32(0)) { continue(i + usize(1)); } else { return false; } } else { return true; }
    }
}
fn quoted(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(usize(2048)) { None => { Option<HeapArray<u8>>::None }, Some(m) => {
        let d = Dyn { buf: m, used: usize(0) };
        let ok = loan_write(d) { |out| all(out, s) };
        let Dyn { buf, used } = d;
        if (ok) { Option<HeapArray<u8>>::Some(buf) } else { release_heap(buf); Option<HeapArray<u8>>::None } }, }
}
fn main() -> unit {
    let a = Array<u8,3>{u8(97), u8(34), u8(1)};
    let q = loan_read(a) { |x| quoted(array_span(x)) };
    match q { None => { unit }, Some(h) => {
        let ok = loan_read(h) { |r| let s = array_span(r); let n = len(s);
            if (n >= usize(6)) { let a0 = read(element(s, usize(0))); let a1 = read(element(s, usize(1))); let a2 = read(element(s, usize(2))); let a3 = read(element(s, usize(3)));
                a0 == u8(97) && a1 == u8(92) && a2 == u8(34) && a3 == u8(37) } else { false } };
        release_heap(h);
        assert(ok) }, }
}
