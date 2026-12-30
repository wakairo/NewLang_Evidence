struct Grown { data: HeapArray<u8>, ok: bool }
fn grow(old: HeapArray<u8>, want: usize) -> Grown {
    if (want == usize(0)) { return Grown { data: old, ok: true }; } else { unit };
    match try_heap_array<u8>(want) {
        None => { Grown { data: old, ok: false } },
        Some(fresh) => { release_heap(old); Grown { data: fresh, ok: true } },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(a) => { let Grown { data, ok } = grow(a, usize(8)); release_heap(data) },
    }
}
