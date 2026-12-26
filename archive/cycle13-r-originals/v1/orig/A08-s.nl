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
fn main() -> unit {
    match try_heap_array<u16>(usize(0)) {
        None => { unit },
        Some(b) => {
            let x = drain_total(b);
            assert(x == m32(0));
            unit
        },
    }
}
