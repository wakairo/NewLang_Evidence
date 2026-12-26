fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let at = loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) {
                release_heap(d);
                break i;
            } else { continue(i + usize(1)); }
        } else {
            release_heap(d);
            break n;
        }
    };
    release_heap(d);
    at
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
