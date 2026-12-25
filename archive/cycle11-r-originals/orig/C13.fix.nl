fn within(b: HeapArray<u8>) -> u8 {
    let v = loan_read(b) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(9) }
    };
    release_heap(b);
    v
}

fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(b) => { let v = within(b); unit },
    }
}
