fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    loop (s = Option<HeapArray<u8>>::Some(d), i = u8(0)) {
        if (i < u8(3)) { continue(s, i + u8(1)); } else {
            match s {
                None => { },
                Some(h) => { release_heap(h); },
            };
            return usize(1);
        }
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
