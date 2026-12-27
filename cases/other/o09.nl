struct Gate { data: HeapArray<u8>, index: usize, uses: u32 }
fn note(g: ref<write,Gate>) -> unit {
    store(g@uses, u32(5));
}
fn fetch(g: ref<write,Gate>) -> u8 {
    let s = array_span(g@data);
    if (read(g@index) < len(s)) {
        note(g);
        read(element(s, read(g@index)))
    } else { u8(111) }
}
fn run(i: usize) -> u8 {
    match try_heap_array<u8>(usize(6)) {
        None => { u8(112) },
        Some(b) => {
            loan_write(b) { |w| store(element(array_span(w), usize(5)), u8(66)) };
            let g = Gate { data: b, index: i, uses: u32(0) };
            let v = loan_write(g) { |w| fetch(w) };
            let Gate { data, index, uses } = g;
            release_heap(data);
            v
        },
    }
}
fn main() -> unit {
    let a = run(usize(5));
    assert(a == u8(66));
    let b = run(usize(6));
    assert(b == u8(111));
}
