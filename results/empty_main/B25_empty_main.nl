fn work(d: HeapArray<u8>, x: u8) -> usize {
    let n = loan_read(d) { |r|
        let s = array_span(r);
        release_heap(d);
        len(s)
    };
    n
}
fn main() -> unit { unit }
