fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let s = loan_read(d) { |r| array_span(r) };
    release_heap(d);
    usize(get(s, usize(0)))
}
fn main() -> unit { unit }
