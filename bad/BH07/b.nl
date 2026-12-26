struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
fn wrap(d: HeapArray<u8>) -> Option<Two> {
    Option<Two>::Some(Two { left: d, right: d })
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match wrap(d) {
        None => { false },
        Some(t) => {
            let Two { left, right } = t;
            release_heap(left);
            release_heap(right);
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
