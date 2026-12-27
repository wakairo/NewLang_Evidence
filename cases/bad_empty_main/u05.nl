fn run(a: HeapArray<u8>, b: HeapArray<u8>, first: bool) -> usize {
    let got = if (first) { release_heap(b); a } else { release_heap(a); b };
    let n = loan_read(a) { |r| len(array_span(r)) };
    release_heap(got);
    n
}
fn main() -> unit { unit }
