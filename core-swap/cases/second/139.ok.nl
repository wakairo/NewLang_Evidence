struct Wrapped { state: HeapArray<u8>, open: bool }
fn close_inner(w: ref<write,Wrapped>) -> unit { store(w@open, false) }
fn release_debug(iter: Wrapped) -> unit {
    loan_write(iter) { |r| close_inner(r) };
    let Wrapped { state, open } = iter;
    release_heap(state)
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let w = Wrapped { state: b, open: true }; release_debug(w) },
    }
}
