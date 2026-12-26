sum Both { Left(HeapArray<u8>), Right(HeapArray<u8>), }
fn shut(b: Both) -> unit {
    match b {
        Left(x) => { release_heap(x); },
        Right(x) => { release_heap(x); },
    }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let p = Both::Left(d);
    let q = Both::Right(d);
    shut(p);
    shut(q);
    true
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
