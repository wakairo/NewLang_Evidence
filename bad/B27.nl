fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn pass(d: HeapArray<u8>) -> HeapArray<u8> { d }
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let v = loan_read(d) { |r|
        let s = array_span(r);
        let e = pass(d);
        let k = get(s, usize(0));
        release_heap(e);
        k
    };
    usize(v)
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
