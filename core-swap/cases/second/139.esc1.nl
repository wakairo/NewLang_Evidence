struct Wrapped { state: HeapArray<u8>, open: bool }
fn close_inner(w: ref<write,Wrapped>) -> unit { store(w@open, false) }
fn release_debug(iter: ref<write,Wrapped>) -> unit {
    close_inner(iter)
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let w = Wrapped { state: b, open: true }; loan_write(w) { |r| release_debug(r) } },
    }
}
