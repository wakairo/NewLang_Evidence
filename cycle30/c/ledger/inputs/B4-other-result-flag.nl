struct Grown { data: HeapArray<u8>, ok: bool }
fn grow(old: HeapArray<u8>, want: usize) -> Grown {
    match try_heap_array<u8>(want) {
        None => { Grown { data: old, ok: false } },
        Some(fresh) => { release_heap(old); Grown { data: fresh, ok: true } },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(a) => {
            let Grown { data, ok } = grow(a, usize(8));
            match try_heap_array<u8>(usize(4)) {
                None => { release_heap(data) },
                Some(other) => {
                    let Grown { data: other_data, ok: other_ok } = grow(other, usize(8));
                    let x = loan_read(data) { |r| let s = array_span(r); if (other_ok) { read(element(s, usize(6))) } else { u8(0) } };
                    release_heap(data);
                    release_heap(other_data)
                },
            }
        },
    }
}
