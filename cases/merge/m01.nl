fn touch(d: HeapArray<u8>, yes: bool) -> HeapArray<u8> {
    let kept = if (yes) {
        loan_write(d) { |w|
            let s = array_span(w);
            if (usize(2) < len(s)) { store(element(s, usize(2)), u8(77)) } else { unit }
        };
        d
    } else { d };
    kept
}
fn third(d: HeapArray<u8>) -> u8 {
    let v = loan_read(d) { |r|
        let s = array_span(r);
        if (usize(2) < len(s)) { read(element(s, usize(2))) } else { u8(255) }
    };
    release_heap(d);
    v
}
fn run(n: usize, yes: bool) -> u8 {
    match try_heap_array<u8>(n) {
        None => { u8(254) },
        Some(b) => { third(touch(b, yes)) },
    }
}
fn main() -> unit {
    let a = run(usize(3), true);
    assert(a == u8(77));
    let b = run(usize(3), false);
    assert(b == u8(0));
    let c = run(usize(2), true);
    assert(c == u8(255));
}
