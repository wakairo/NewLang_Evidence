fn run(d: HeapArray<u8>) -> u8 {
    let v = loan_read(d) { |r|
        let s = array_span(r);
        release_heap(d);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(3) }
    };
    v
}
fn main() -> unit { unit }
