fn refill(d: HeapArray<u8>, n: usize) -> HeapArray<u8> {
    match try_heap_array<u8>(n) {
        None => { d },
        Some(fresh) => {
            loan_read(fresh) { |r| loan_write(d) { |w|
                let from = array_span(r);
                let to = array_span(w);
                if (len(from) == len(to)) { copy_elements(to, from) } else { unit }
            } };
            d
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { release_heap(refill(b, usize(2))) },
    }
}
