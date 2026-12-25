struct Text { data: HeapArray<u8>, used: usize }
fn fill(s: span<write,u8>, v: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), v); continue(i + usize(1)); } else { return unit; }
    }
}
fn sum(s: span<read,u8>) -> u32 {
    loop (i = usize(0), t = u32(0)) {
        if (i < len(s)) {
            let v = u32(read(element(s, i)));
            let low = t % u32(65536);
            continue(i + usize(1), low + v);
        } else { return t; }
    }
}
fn push(t: ref<write,Text>, x: u8) -> bool {
    let out = array_span(t@data);
    let at = read(t@used);
    if (at < len(out)) { store(element(out, at), x); store(t@used, at + usize(1)); true } else { false }
}
fn cycle(n: usize) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(0) },
        Some(a) => { release_heap(a); u32(1) },
    }
}
fn work(n: usize, v: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(0) },
        Some(a) => {
            loan_write(a) { |w| fill(array_span(w), v) };
            let r = loan_read(a) { |w| sum(array_span(w)) };
            release_heap(a);
            r
        },
    }
}
fn pushes(n: usize, v: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(0) },
        Some(a) => {
            let t = Text { data: a, used: usize(0) };
            loop (i = usize(0)) {
                if (i < n) { let ok = loan_write(t) { |w| push(w, v) }; continue(i + usize(1)); } else { break unit; }
            };
            let u = t@used;
            let Text { data, used } = t;
            let r = loan_read(data) { |w| sum(array_span(w)) };
            release_heap(data);
            r
        },
    }
}
fn main() -> unit { let a = cycle(usize(3)); let b = work(usize(3), u8(1)); let c = pushes(usize(3), u8(1)); unit }
