fn finish(d: HeapArray<u8>) -> unit { release_heap(d) }
fn run(d: HeapArray<u8>) -> u8 {
    finish(d);
    loan_read(d) { |r|
        let s = array_span(r);
        if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(3) }
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let v = run(b); assert(v == u8(0)); },
    }
}
