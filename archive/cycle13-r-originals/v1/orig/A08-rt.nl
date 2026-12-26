fn drain_total(b: HeapArray<u16>) -> m32 {
    let total = loan_read(b) { |r|
        let s = array_span(r);
        loop (i = usize(0), acc = m32(0)) {
            if (i < len(s)) {
                let x = read(element(s, i));
                continue(i + usize(1), acc + m32(x));
            } else {
                break acc;
            }
        }
    };
    release_heap(b);
    total
}
fn relay_call(b: HeapArray<u16>) -> m32 {
    drain_total(b)
}
fn main() -> unit {
    match try_heap_array<u16>(usize(5)) {
        None => { unit },
        Some(b) => {
            loan_write(b) { |w|
                let s = array_span(w);
                if (usize(0) < len(s) && usize(1) < len(s)) {
                    store(element(s, usize(0)), u16(65535));
                    store(element(s, usize(1)), u16(700));
                } else {
                }
            };
            let x = relay_call(b);
            assert(x == m32(66235));
            unit
        },
    }
}
