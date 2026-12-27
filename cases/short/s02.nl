struct Box { data: HeapArray<u8>, used: usize }
fn used(t: ref<read,Box>) -> usize { read(t@used) }
fn room(t: ref<read,Box>) -> usize { len(array_span(t@data)) }
fn full(t: ref<read,Box>) -> bool { used(t) >= room(t) }
fn empty(t: ref<read,Box>) -> bool { used(t) == usize(0) }
fn partial(t: ref<read,Box>) -> bool { if (full(t)) { false } else { if (empty(t)) { false } else { true } } }
fn state(t: ref<read,Box>) -> u8 {
    if (partial(t)) { u8(2) } else { if (full(t)) { u8(3) } else { if (empty(t)) { u8(1) } else { u8(0) } } }
}
fn check(n: usize, k: usize) -> u8 {
    let b = match try_heap_array<u8>(n) { Some(v) => { v }, None => { return u8(9); } };
    let t = Box { data: b, used: k };
    let s = loan_read(t) { |r| state(r) };
    let Box { data, used: kept } = t;
    release_heap(data);
    s
}
fn main() -> unit {
    let a = check(usize(4), usize(0));
    assert(a == u8(1));
    let b = check(usize(4), usize(2));
    assert(b == u8(2));
    let c = check(usize(4), usize(4));
    assert(c == u8(3));
}
