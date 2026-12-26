sum Any { Words(HeapArray<u16>), Nothing, }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let a = Any::Words(d);
    match a {
        Nothing => { false },
        Words(w) => {
            release_heap(w);
            true
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
