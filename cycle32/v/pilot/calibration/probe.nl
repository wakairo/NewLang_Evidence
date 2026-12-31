unchecked extern(c) fn pilot_alloc_role(role: u64) -> unit;

export(c) fn pilot_probe(old_value: u32, new_value: u32, n: u64) -> u32 {
    if (n < u64(1) || n > u64(4096)) { return old_value; } else { unit };
    let count = usize(n);
    pilot_alloc_role(u64(1));
    let bounds = match try_heap_array<u32>(count) {
        None => { return old_value; }, Some(a) => { a },
    };
    pilot_alloc_role(u64(2));
    let values = match try_heap_array<u32>(count) {
        None => { release_heap(bounds); return old_value; }, Some(b) => { b },
    };
    loan_write(bounds) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { store(element(s, usize(0)), old_value); } else { unit };
    };
    loan_write(values) { |r|
        let s = array_span(r);
        if (len(s) > usize(0)) { store(element(s, len(s) - usize(1)), new_value); } else { unit };
    };
    let result = loan_read(values) { |r|
        let s = array_span(r);
        if (len(s) > usize(0)) { read(element(s, len(s) - usize(1))) } else { old_value }
    };
    release_heap(values);
    release_heap(bounds);
    result
}
