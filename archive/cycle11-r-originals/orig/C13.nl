fn within(b: HeapArray<u8>) -> u8 {
    loan_read(b) { |r|
        let s = array_span(r);
        release_heap(b);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(9) }
    }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(b) => { let v = within(b); unit },
    }
}
