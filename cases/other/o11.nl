struct Tape { data: HeapArray<usize>, head: usize }
fn stamp(t: ref<write,Tape>, x: usize) -> bool {
    let s = array_span(t@data);
    if (read(t@head) < len(s)) {
        store(element(s, usize(0)), usize(4000000));
        store(element(s, read(t@head)), x);
        true
    } else { false }
}
fn run(h: usize) -> usize {
    match try_heap_array<usize>(usize(4)) {
        None => { usize(1) },
        Some(b) => {
            let t = Tape { data: b, head: h };
            let ok = loan_write(t) { |w| stamp(w, usize(17)) };
            let v = loan_read(t) { |r| read(element(array_span(r@data), usize(3))) };
            let Tape { data, head } = t;
            release_heap(data);
            if (ok) { v } else { usize(2) }
        },
    }
}
fn main() -> unit {
    let a = run(usize(3));
    assert(a == usize(17));
    let b = run(usize(2));
    assert(b == usize(0));
    let c = run(usize(4));
    assert(c == usize(2));
}
