fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn keep(o: Option<HeapArray<u8>>) -> usize {
    match o {
        None => { usize(0) },
        Some(e) => {
            release_heap(e);
            usize(1)
        },
    }
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    loop (i = usize(0)) {
        if (i < usize(3)) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { return keep(Option<HeapArray<u8>>::Some(d)); } else {
                let k = keep(Option<HeapArray<u8>>::Some(d));
                continue(k);
            }
        } else {
            release_heap(d);
            return i;
        }
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            let r = work(d, u8(7));
            unit
        },
    }
}
