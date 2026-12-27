struct Text { data: HeapArray<u8>, used: usize }
fn run(d: HeapArray<u8>) -> usize {
    let t = Text { data: d, used: usize(1) };
    loan_write(d) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) { store(element(s, usize(0)), u8(1)) } else { unit }
    };
    let Text { data, used } = t;
    release_heap(data);
    used
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let n = run(b); assert(n == usize(1)); },
    }
}
