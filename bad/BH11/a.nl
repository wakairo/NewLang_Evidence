struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => {
            release_heap(d);
            false
        },
        Some(e) => {
            let o = Option<Two>::Some(Two { left: d, right: e });
            match o {
                None => { false },
                Some(t) => {
                    let Two { left, right } = t;
                    release_heap(left);
                    true
                },
            }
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
