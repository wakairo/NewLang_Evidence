fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    let o = Option<HeapArray<u8>>::Some(d);
    loop (i = usize(0)) {
        if (i < usize(3)) {
            match o {
                None => { continue(i + usize(1)); },
                Some(e) => {
                    release_heap(e);
                    return usize(x);
                },
            }
        } else {
            match o {
                None => { return i; },
                Some(e) => {
                    release_heap(e);
                    return i;
                },
            }
        }
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            let r = work(d, u8(7));
            unit
        },
    }
}
