fn last_of_second(a: HeapArray<u8>, b: HeapArray<u8>) -> u8 {
    let v = loan_read(a) { |p|
        loan_read(b) { |q|
            let s = array_span(p);
            let t = array_span(q);
            if (usize(3) < len(t)) { read(element(t, usize(3))) } else { u8(0) }
        }
    };
    release_heap(a);
    release_heap(b);
    v
}

fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(2)) {
                None => { release_heap(a) },
                Some(b) => { let v = last_of_second(a, b); unit },
            }
        },
    }
}
