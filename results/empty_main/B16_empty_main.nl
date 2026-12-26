fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn work(a: HeapArray<u8>, b: HeapArray<u8>, x: u8) -> usize {
    let r = if (x == u8(0)) {
        release_heap(b);
        a
    } else {
        release_heap(a);
        b
    };
    let v = loan_read(a) { |q| get(array_span(q), usize(0)) };
    release_heap(r);
    usize(v)
}
fn main() -> unit { unit }
