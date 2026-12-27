struct Frame { data: HeapArray<u16>, start: usize, count: usize, seen: bool }
fn total(t: ref<write,Frame>) -> u32 {
    let s = array_span(t@data);
    if (read(t@start) <= len(s)) {
        let room = len(s) - read(t@start);
        if (read(t@count) <= room) {
            store(t@seen, true);
            let part = subspan(s, read(t@start), read(t@count));
            loop (i = usize(0), n = u32(0)) {
                if (i < len(part)) {
                    if (n < u32(1000000)) { continue(i + usize(1), n + u32(read(element(part, i)))); } else { break n; }
                } else { break n; }
            }
        } else { u32(500) }
    } else { u32(501) }
}
fn run(start: usize, count: usize) -> u32 {
    let b = match try_heap_array<u16>(usize(4)) { Some(v) => { v }, None => { return u32(502); } };
    loan_write(b) { |w|
        let s = array_span(w);
        store(element(s, usize(0)), u16(1));
        store(element(s, usize(1)), u16(20));
        store(element(s, usize(2)), u16(300));
        store(element(s, usize(3)), u16(4000))
    };
    let t = Frame { data: b, start: start, count: count, seen: false };
    let n = loan_write(t) { |w| total(w) };
    let Frame { data, start: s0, count: c0, seen } = t;
    release_heap(data);
    if (seen) { n } else { u32(503) }
}
fn main() -> unit {
    let a = run(usize(1), usize(2));
    assert(a == u32(320));
    let b = run(usize(4), usize(0));
    assert(b == u32(0));
    let c = run(usize(2), usize(3));
    assert(c == u32(503));
}
