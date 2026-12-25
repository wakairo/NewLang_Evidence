fn after_branch(b: HeapArray<u8>, big: bool) -> u8 {
    let v = if (big) {
        loan_write(b) { |w|
            let s = array_span(w);
            if (usize(2) < len(s)) { store(element(s, usize(2)), u8(3)); } else { };
            u8(3)
        }
    } else { u8(1) };
    release_heap(b);
    v
}

fn in_branches(b: HeapArray<u8>, big: bool) -> u8 {
    if (big) {
        release_heap(b);
        u8(30)
    } else {
        let v = loan_read(b) { |r| if (len(array_span(r)) == usize(3)) { u8(10) } else { u8(11) } };
        release_heap(b);
        v
    }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(3)) {
        None => { unit },
        Some(b) => { let v = after_branch(b, true); assert(v == u8(3)); unit },
    };
    match try_heap_array<u8>(usize(3)) {
        None => { unit },
        Some(b) => { let v = after_branch(b, false); assert(v == u8(1)); unit },
    };
    match try_heap_array<u8>(usize(3)) {
        None => { unit },
        Some(b) => { let v = in_branches(b, true); assert(v == u8(30)); unit },
    };
    match try_heap_array<u8>(usize(3)) {
        None => { unit },
        Some(b) => { let v = in_branches(b, false); assert(v == u8(10)); unit },
    }
}
