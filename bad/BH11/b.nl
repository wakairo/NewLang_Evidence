struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
sum Kept { Pairs(Two), Zero, }
fn shut(k: Kept) -> unit {
    match k {
        Zero => { },
        Pairs(t) => {
            let Two { left, right } = t;
            release_heap(right);
        },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => {
            release_heap(d);
            false
        },
        Some(e) => {
            shut(Kept::Pairs(Two { left: d, right: e }));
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
