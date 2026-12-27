fn fill(d: HeapArray<u8>, from: u8, upward: bool) -> HeapArray<u8> {
    if (upward) {
        loop (i = usize(0), v = from) {
            let more = loan_write(d) { |w|
                let s = array_span(w);
                if (i < len(s)) { store(element(s, i), v); true } else { false }
            };
            if (more) {
                if (i < usize(100)) {
                    if (v < u8(250)) { continue(i + usize(1), v + u8(1)); } else { break unit; }
                } else { break unit; }
            } else { break unit; }
        };
        d
    } else { d }
}
fn sum_all(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r|
        let s = array_span(r);
        loop (i = usize(0), t = u32(0)) {
            if (i < len(s)) {
                if (t < u32(60000)) { continue(i + usize(1), t + u32(read(element(s, i)))); } else { break t; }
            } else { break t; }
        }
    };
    release_heap(d);
    t
}
fn run(n: usize, up: bool) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(7) },
        Some(d) => { sum_all(fill(fill(d, u8(1), true), u8(100), up)) },
    }
}
fn main() -> unit {
    let a = run(usize(4), false);
    assert(a == u32(10));
    let b = run(usize(4), true);
    assert(b == u32(406));
    let c = run(usize(0), true);
    assert(c == u32(0));
}
