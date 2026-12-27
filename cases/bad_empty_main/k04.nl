fn first(d: HeapArray<u8>) -> u8 {
    let n = loan_read(d) { |r| len(array_span(r)) };
    if (n == usize(0)) { return u8(0); } else { unit };
    let v = loan_read(d) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(1) }
    };
    release_heap(d);
    v
}
fn main() -> unit { unit }
