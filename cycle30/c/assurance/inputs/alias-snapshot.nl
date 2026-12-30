fn set_index(out: ref<write,usize>, value: usize) -> unit { store(out, value) }
fn pick(a: HeapArray<u8>, i: usize) -> u8 {
    let slot = i;
    let value = loan_read(a) { |r|
        let s = array_span(r);
        let before = loan_read(slot) { |q| read(q) };
        if (len(s) == usize(8) && before < usize(8)) {
            loan_write(slot) { |w| set_index(w, usize(9)) };
            let now = loan_read(slot) { |q| read(q) };
            read(element(s, before))
        } else { u8(0) }
    };
    release_heap(a);
    value
}
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(a) => { let x = pick(a, usize(3)); assert(x == u8(0)) },
    }
}
