fn sum8(s: span<read,u8>) -> u32 {
    loop (i = usize(0), acc = u32(0)) {
        if (i < len(s)) {
            let x = u32(read(element(s, i)));
            if (acc < u32(4000000000)) { continue(i + usize(1), acc + x); } else { return acc; }
        } else { return acc; }
    }
}
fn fill(s: span<write,u8>, k: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), k); continue(i + usize(1)); } else { return unit; }
    }
}
fn eat_opt(o: Option<HeapArray<u8>>) -> u32 {
    match o {
        None => { u32(0) },
        Some(d) => {
            let t = loan_read(d) { |r| sum8(array_span(r)) };
            release_heap(d);
            t
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match try_heap_array<u8>(n) {
        None => { u32(4294967295) },
        Some(d) => {
            loan_write(d) { |w| fill(array_span(w), k) };
            eat_opt(Option<HeapArray<u8>>::Some(d))
        },
    }
}
